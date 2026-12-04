from __future__ import annotations

import json
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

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
            "Initial idea", "tester", "YnifedOS", ["focus", "confidence"],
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
