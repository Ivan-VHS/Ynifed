from __future__ import annotations

import io
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from ynifed.analytics import calculate_health
from ynifed.audit import AuditTrail
from ynifed.covenant import verify_pact_implementation
from ynifed.domain import Relation
from ynifed.lsp import handle_hover_request
from ynifed.maintenance import find_ghosts
from ynifed.risk import assess_risk
from ynifed.storage import Storage
from ynifed.temporal_diff import analyze_logic_evolution, lexical_similarity, render_evolution_svg


def timestamp_us(value: str) -> int:
    return int(datetime.fromisoformat(value).replace(tzinfo=timezone.utc).timestamp() * 1_000_000)


class ExtensionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp.name) / "extensions.db"
        self.db = Storage(self.db_path)

    def tearDown(self) -> None:
        self.db.close()
        self.temp.cleanup()

    def test_covenant_uses_explicit_criteria_and_documented_deviations(self) -> None:
        snap = self.db.capture_snapshot(
            "Implement a persistent index", "tester", metadata={
                "required_concepts": json.dumps(["SQLite", "WAL"])
            }
        )
        violations = verify_pact_implementation(snap, "+ SQLite backend\n")
        self.assertEqual(len(violations), 1)
        self.assertEqual(violations[0].severity, "critical")
        downgraded = verify_pact_implementation(
            snap, "+ SQLite backend\n", {"WAL": "Deferred to the next migration"}
        )
        self.assertEqual(downgraded[0].severity, "warning")
        no_rules = self.db.capture_snapshot("General note", "tester")
        self.assertEqual(verify_pact_implementation(no_rules, "+ code\n")[0].severity, "warning")

    def test_temporal_diff_and_svg_escape(self) -> None:
        old = self.db.capture_snapshot("Build a SQLite index", "tester", emotions=["uncertainty"])
        new = self.db.capture_snapshot("Build a SQLite index with WAL support", "tester", emotions=["confidence"])
        self.assertGreater(lexical_similarity(old.content, new.content), 0.5)
        changes = analyze_logic_evolution(old, new)
        self.assertTrue(any(item.type == "refinement" for item in changes))
        svg = render_evolution_svg([old, new])
        self.assertIn("<svg", svg)
        self.assertNotIn("<index>", svg)

    def test_analytics_empty_and_weekly_aggregation(self) -> None:
        empty = calculate_health([])
        self.assertEqual(empty.total_snapshots, 0)
        self.assertEqual(empty.frustration_ratio, 0.0)
        first = self.db.capture_snapshot(
            "Blocked by a migration", "tester", emotions=["frustration", "uncertainty"],
            metadata={"module": "storage"}
        )
        second = self.db.capture_snapshot(
            "A working path", "tester", emotions=["breakthrough"],
            metadata={"module": "storage"}
        )
        report = calculate_health([first, second])
        self.assertEqual(report.total_snapshots, 2)
        self.assertEqual(report.frustration_ratio, 0.5)
        self.assertEqual(report.breakthrough_ratio, 0.5)
        self.assertEqual(report.hot_modules, {"storage": 1})
        self.assertEqual(report.uncertainty_trend[0]["uncertainty_count"], 1)

    def test_audit_chain_verifies_and_rejects_tampering(self) -> None:
        snap = self.db.capture_snapshot("Decision record", "tester")
        trail = AuditTrail(self.db)
        key = b"test-only-secret-key-32-bytes!!"
        entry = trail.sign_snapshot(snap.snapshot_id, "tester", key)
        self.assertEqual(entry.sequence, 1)
        self.assertTrue(trail.verify_chain(key)[0])
        self.assertFalse(trail.verify_chain(b"another-secret-key-32-bytes!!")[0])
        with self.assertRaises(Exception):
            with self.db._transaction() as connection:
                connection.execute(
                    "UPDATE audit_entries SET signer = ? WHERE sequence = 1", ("tampered",)
                )
        self.assertTrue(trail.verify_chain(key)[0])

    def test_risk_score_combines_documented_signals(self) -> None:
        now = 1_800_000_000_000_000
        recent = []
        for index in range(6):
            snap = self.db.capture_snapshot("history {}".format(index), "tester", "project")
            with self.db._transaction() as connection:
                connection.execute(
                    "UPDATE snapshots SET timestamp_created = ? WHERE snapshot_id = ?",
                    (now - 1_000_000, snap.snapshot_id),
                )
            recent.append(self.db.load_snapshot(snap.snapshot_id))
        candidate = self.db.capture_snapshot(
            "New uncertain direction", "tester", "project", ["uncertainty"]
        )
        candidate = type(candidate)(
            **{**candidate.to_dict(), "relations": (Relation("older", "contradicts"),)}
        )
        result = assess_risk(candidate, [item for item in recent if item is not None], now)
        self.assertEqual(result.risk_score, 1.0)
        self.assertEqual(len(result.risk_factors), 3)
        self.assertIn("prototype", result.recommended_action.lower())

    def test_lsp_hover_uses_file_line_metadata(self) -> None:
        source_file = str((Path(self.temp.name) / "example.py").resolve())
        snap = self.db.capture_snapshot(
            "The parser uses a stable state machine", "tester",
            metadata={"code_file": source_file, "code_line_start": "12", "code_line_end": "20"}
        )
        response = handle_hover_request(self.db, {
            "textDocument": {"uri": Path(source_file).as_uri()},
            "position": {"line": 11, "character": 0},
        })
        self.assertIsNotNone(response)
        self.assertIn(snap.snapshot_id, response["contents"]["value"])
        self.assertIsNone(handle_hover_request(self.db, {
            "textDocument": {"uri": Path(source_file).as_uri()},
            "position": {"line": 25, "character": 0},
        }))

    @unittest.skipUnless(shutil.which("git"), "git is required for branch inspection tests")
    def test_ghost_branch_finder_is_read_only(self) -> None:
        repo = Path(self.temp.name) / "repo"
        repo.mkdir()
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        subprocess.run(["git", "-C", str(repo), "config", "user.name", "Tester"], check=True)
        subprocess.run(["git", "-C", str(repo), "config", "user.email", "tester@example.invalid"], check=True)
        (repo / "file.txt").write_text("seed", encoding="utf-8")
        old_time = 1_790_000_000
        env = dict(os.environ)
        env["GIT_AUTHOR_DATE"] = "@{} +0000".format(old_time)
        env["GIT_COMMITTER_DATE"] = "@{} +0000".format(old_time)
        subprocess.run(["git", "-C", str(repo), "add", "file.txt"], check=True, env=env)
        subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", "seed"], check=True, env=env)
        branches_before = subprocess.check_output(
            ["git", "-C", str(repo), "branch", "--list"], text=True
        )
        ghosts = find_ghosts(repo, inactive_days=90, now=old_time + 100 * 86400)
        branches_after = subprocess.check_output(
            ["git", "-C", str(repo), "branch", "--list"], text=True
        )
        self.assertEqual(branches_before, branches_after)
        self.assertEqual(len(ghosts), 1)
        self.assertGreater(ghosts[0].days_inactive, 90)


if __name__ == "__main__":
    unittest.main()
