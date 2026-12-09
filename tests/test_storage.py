from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

from ynifed.domain import ConflictError, ValidationError
from ynifed.storage import Storage


class StorageTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp.name) / "ynifed.db"
        self.db = Storage(self.db_path)

    def tearDown(self) -> None:
        self.db.close()
        self.temp.cleanup()

    def test_capture_and_round_trip(self) -> None:
        created = self.db.capture_snapshot(
            "Initial idea", "tester", "DAK", ["focus", "confidence"],
            {"source": "test"},
        )
        loaded = self.db.load_snapshot(created.snapshot_id)
        self.assertIsNotNone(loaded)
        assert loaded is not None
        self.assertEqual(loaded.content, "Initial idea")
        self.assertEqual(loaded.emotional_markers, frozenset({"focus", "confidence"}))
        self.assertEqual(loaded.metadata["source"], "test")
        self.assertEqual(len(self.db.revision_history(created.snapshot_id)), 1)

    def test_branch_requires_reason_and_persists(self) -> None:
        snap = self.db.capture_snapshot("Idea", "tester")
        with self.assertRaises(ValidationError):
            self.db.add_branch(snap.snapshot_id, "Alternative", " ")
        branch = self.db.add_branch(snap.snapshot_id, "Alternative", "Too expensive")
        loaded = self.db.load_snapshot(snap.snapshot_id)
        assert loaded is not None
        self.assertEqual(loaded.branches[0].branch_id, branch.branch_id)
        self.assertEqual(loaded.branches[0].rejection_reason, "Too expensive")

    def test_relation_rules_and_cycle_guard(self) -> None:
        left = self.db.capture_snapshot("Left", "tester")
        right = self.db.capture_snapshot("Right", "tester")
        self.db._connection.execute(
            "UPDATE snapshots SET timestamp_created = 100 WHERE snapshot_id IN (?, ?)",
            (left.snapshot_id, right.snapshot_id),
        )
        self.db._connection.execute(
            "UPDATE snapshots SET timestamp_modified = 100 WHERE snapshot_id IN (?, ?)",
            (left.snapshot_id, right.snapshot_id),
        )
        self.db.add_relation(left.snapshot_id, right.snapshot_id, "extends", "first edge")
        with self.assertRaises(ValidationError):
            self.db.add_relation(right.snapshot_id, left.snapshot_id, "depends_on", "cycle")
        with self.assertRaises(ValidationError):
            self.db.add_relation(left.snapshot_id, left.snapshot_id, "parallel")

    def test_evolve_retains_all_content_revisions(self) -> None:
        snap = self.db.capture_snapshot("Version one", "tester")
        with self.assertRaises(ValidationError):
            self.db.evolve(snap.snapshot_id, "Must not commit", expected_version=1, emotion="unknown")
        unchanged = self.db.load_snapshot(snap.snapshot_id)
        self.assertIsNotNone(unchanged)
        assert unchanged is not None
        self.assertEqual((unchanged.content, unchanged.version), ("Version one", 1))
        evolved = self.db.evolve(
            snap.snapshot_id, "Version two", expected_version=1, emotion="confidence"
        )
        self.assertEqual(evolved.version, 2)
        self.assertEqual(evolved.content, "Version two")
        self.assertIn("confidence", evolved.emotional_markers)
        history = self.db.revision_history(snap.snapshot_id)
        self.assertEqual([item["content"] for item in history], ["Version one", "Version two"])
        with self.assertRaises(ConflictError):
            self.db.evolve(snap.snapshot_id, "Stale write", expected_version=1)

    def test_remove_cascades_relations_and_branches(self) -> None:
        older = self.db.capture_snapshot("Older", "tester")
        newer = self.db.capture_snapshot("Newer", "tester")
        self.db.add_relation(newer.snapshot_id, older.snapshot_id, "extends")
        self.db.add_branch(older.snapshot_id, "Alternative", "Rejected")
        self.db.remove_snapshot(older.snapshot_id)
        loaded = self.db.load_snapshot(newer.snapshot_id)
        assert loaded is not None
        self.assertEqual(loaded.relations, ())
        self.assertIsNone(self.db.load_snapshot(older.snapshot_id))

    def test_json_and_graphml_exports_are_parseable(self) -> None:
        first = self.db.capture_snapshot("Idea & <text>", "tester", "project")
        second = self.db.capture_snapshot("Next", "tester", "project")
        self.db.add_relation(second.snapshot_id, first.snapshot_id, "extends")
        data = json.loads(self.db.export_json("project"))
        self.assertEqual(data["stats"]["total_snapshots"], 2)
        root = ET.fromstring(self.db.export_graphml("project"))
        ns = {"g": "http://graphml.graphdrawing.org/xmlns"}
        self.assertEqual(len(root.findall(".//g:node", ns)), 2)
        self.assertEqual(len(root.findall(".//g:edge", ns)), 1)

    def test_lifecycle_state_transitions_and_history(self) -> None:
        snap = self.db.capture_snapshot("Track lifecycle", "tester")
        self.assertEqual(self.db.get_lifecycle_status(snap.snapshot_id), "proposed")
        self.assertEqual(
            self.db.set_lifecycle_status(snap.snapshot_id, "abandoned", "not selected"),
            "abandoned",
        )
        self.assertEqual(self.db.get_lifecycle_status(snap.snapshot_id), "abandoned")
        history = self.db.lifecycle_history(snap.snapshot_id)
        self.assertEqual(history[0]["previous_status"], "proposed")
        self.assertEqual(history[0]["new_status"], "abandoned")
        with self.assertRaises(ValidationError):
            self.db.set_lifecycle_status(snap.snapshot_id, "proposed", "invalid reverse transition")

    def test_ide_context_bindings_are_relative_and_queryable(self) -> None:
        snap = self.db.capture_snapshot("Parser decision", "tester")
        binding = self.db.bind_context(snap.snapshot_id, "src/parser.ynf", 10, 20)
        self.assertEqual(binding["file_path"], "src/parser.ynf")
        matches = self.db.contexts_for_line("src/parser.ynf", 15)
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0]["snapshot"].snapshot_id, snap.snapshot_id)
        self.assertEqual(self.db.contexts_for_line("src/parser.ynf", 21), [])
        with self.assertRaises(ValidationError):
            self.db.bind_context(snap.snapshot_id, "../secret.txt", 1, 2)
        with self.assertRaises(ValidationError):
            self.db.bind_context(snap.snapshot_id, "C:/secret/file.py", 1, 2)

    def test_audit_chain_seals_revisions_and_detects_tampering(self) -> None:
        first = self.db.capture_snapshot("First decision", "tester")
        second = self.db.capture_snapshot("Second decision", "tester")
        one = self.db.seal_snapshot(first.snapshot_id)
        repeat = self.db.seal_snapshot(first.snapshot_id)
        self.assertTrue(repeat.get("already_sealed"))
        self.assertEqual(one["entry_hash"], repeat["entry_hash"])
        self.db.evolve(first.snapshot_id, "First decision refined")
        self.db.seal_snapshot(first.snapshot_id)
        self.db.seal_snapshot(second.snapshot_id)
        verified = self.db.verify_audit_chain()
        self.assertTrue(verified["valid"])
        self.assertEqual(verified["entries"], 3)
        self.db._connection.execute(
            "UPDATE audit_entries SET payload_json = '{}' WHERE sequence = 2"
        )
        self.assertFalse(self.db.verify_audit_chain()["valid"])

    def test_gpg_signature_insert_race_reports_existing_signature(self) -> None:
        snapshot = self.db.capture_snapshot("Concurrent signature", "tester")
        sealed = self.db.seal_snapshot(snapshot.snapshot_id)
        existing_signature = (
            "-----BEGIN PGP SIGNATURE-----\\n"
            "concurrent-writer-signature\\n"
            "-----END PGP SIGNATURE-----\\n"
        )
        generated = subprocess.CompletedProcess(
            args=["gpg"], returncode=0,
            stdout=(
                "-----BEGIN PGP SIGNATURE-----\\n"
                "late-generated-signature\\n"
                "-----END PGP SIGNATURE-----\\n"
            ).encode("ascii"),
            stderr=b"",
        )

        def insert_from_concurrent_writer(_args, **_kwargs):
            self.db._connection.execute(
                """INSERT INTO audit_signatures
                   (sequence, signer_key_id, signature_armored, created_at)
                   VALUES (?, ?, ?, ?)""",
                (sealed["sequence"], "tester@example.org", existing_signature, 123),
            )
            self.db._connection.commit()
            return generated

        with patch(
            "ynifed.storage.subprocess.run",
            side_effect=insert_from_concurrent_writer,
        ) as run:
            signed = self.db.sign_audit_entry(
                sealed["sequence"], "tester@example.org"
            )

        self.assertEqual(run.call_count, 1)
        self.assertTrue(signed["already_signed"])
        self.assertEqual(signed["signature_armored"], existing_signature)
        self.assertEqual(signed["created_at"], 123)

    def test_gpg_signatures_are_optional_and_verifiable(self) -> None:
        snap = self.db.capture_snapshot("Signed decision", "tester")
        sealed = self.db.seal_snapshot(snap.snapshot_id)
        signature = (
            "-----BEGIN PGP SIGNATURE-----\\n"
            "mock-detached-signature\\n"
            "-----END PGP SIGNATURE-----\\n"
        ).encode("ascii")
        completed = subprocess.CompletedProcess(
            args=["gpg"], returncode=0, stdout=signature, stderr=b""
        )
        with patch("ynifed.storage.subprocess.run", return_value=completed) as run:
            signed = self.db.sign_audit_entry(sealed["sequence"], "tester@example.org")
        self.assertEqual(signed["signer_key_id"], "tester@example.org")
        self.assertIn("BEGIN PGP SIGNATURE", signed["signature_armored"])
        self.assertEqual(run.call_args.args[0][0], "gpg")

        verified = subprocess.CompletedProcess(
            args=["gpg"], returncode=0, stdout="", stderr=""
        )
        with patch("ynifed.storage.subprocess.run", return_value=verified):
            result = self.db.verify_audit_signatures()
        self.assertTrue(result["valid"])
        self.assertEqual(result["verified_count"], 1)

        rejected = subprocess.CompletedProcess(
            args=["gpg"], returncode=1, stdout="", stderr="BAD signature"
        )
        with patch("ynifed.storage.subprocess.run", return_value=rejected):
            result = self.db.verify_audit_signatures()
        self.assertFalse(result["valid"])
        self.assertEqual(result["failed"][0]["reason"], "BAD signature")

    def test_schema_v3_upgrade_preserves_existing_snapshots(self) -> None:
        snap = self.db.capture_snapshot("Pre-migration decision", "tester")
        self.db._connection.execute("DROP TABLE audit_signatures")
        self.db._connection.execute("DROP TABLE audit_entries")
        self.db._connection.execute("DROP TABLE snapshot_contexts")
        self.db._connection.execute("DROP TABLE snapshot_status_events")
        self.db._connection.execute("DELETE FROM schema_migrations WHERE version IN (2, 3)")
        self.db.close()

        upgraded = Storage(self.db_path)
        try:
            restored = upgraded.load_snapshot(snap.snapshot_id)
            self.assertIsNotNone(restored)
            versions = {
                row["version"] for row in upgraded._connection.execute(
                    "SELECT version FROM schema_migrations"
                ).fetchall()
            }
            self.assertIn(1, versions)
            self.assertIn(2, versions)
            self.assertIn(3, versions)
            tables = {
                row["name"] for row in upgraded._connection.execute(
                    "SELECT name FROM sqlite_master WHERE type = 'table'"
                ).fetchall()
            }
            self.assertTrue({"audit_entries", "audit_signatures", "snapshot_contexts",
                             "snapshot_status_events"}.issubset(tables))
        finally:
            upgraded.close()
            self.db = Storage(self.db_path)

    def test_backup_is_consistent(self) -> None:
        snap = self.db.capture_snapshot("Backup me", "tester")
        destination = Path(self.temp.name) / "backup" / "copy.db"
        self.db.backup(destination)
        with Storage(destination) as restored:
            loaded = restored.load_snapshot(snap.snapshot_id)
            self.assertIsNotNone(loaded)
            assert loaded is not None
            self.assertEqual(loaded.content, "Backup me")


if __name__ == "__main__":
    unittest.main()
