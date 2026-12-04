from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from ynifed.analytics import calculate_health
from ynifed.audit import AuditTrail
from ynifed.covenant import verify_pact_implementation
from ynifed.domain import Snapshot
from ynifed.lsp import handle_hover_request
from ynifed.risk import assess_risk
from ynifed.storage import Storage
from ynifed.temporal_diff import analyze_logic_evolution, lexical_similarity, render_evolution_svg


class ExtensionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.db = Storage(Path(self.temp.name) / "test.db")

    def tearDown(self) -> None:
        self.db.close()
        self.temp.cleanup()

    def test_hmac_audit_chain_and_wrong_key(self) -> None:
        snap = self.db.capture_snapshot("Decision", "tester")
        trail = AuditTrail(self.db)
        trail.sign_snapshot(snap.snapshot_id, "tester", b"secret-key-with-16-bytes")
        trail.sign_snapshot(snap.snapshot_id, "reviewer", b"secret-key-with-16-bytes")
        valid, message = trail.verify_chain(b"secret-key-with-16-bytes")
        self.assertTrue(valid, message)
        invalid, _ = trail.verify_chain(b"different-secret-key")
        self.assertFalse(invalid)
        self.assertEqual(len(trail.entries()), 2)

    def test_project_health_aggregates_opt_in_markers(self) -> None:
        self.db.capture_snapshot(
            "Decision A", "tester", "DAK", ["frustration", "uncertainty"],
            {"module": "parser"},
        )
        self.db.capture_snapshot(
            "Decision B", "tester", "DAK", ["breakthrough"],
            {"module": "parser"},
        )
        report = calculate_health(self.db.load_all_snapshots("DAK"))
        self.assertEqual(report.total_snapshots, 2)
        self.assertEqual(report.frustration_ratio, 0.5)
        self.assertEqual(report.breakthrough_ratio, 0.5)
        self.assertEqual(report.hot_modules, {"parser": 1})

    def test_risk_is_bounded_and_explained(self) -> None:
        current = Snapshot(
            snapshot_id="risk-snapshot", content="idea", author="tester",
            project_context="DAK", timestamp_created=1_000_000,
            timestamp_modified=1_000_000, emotional_markers=frozenset({"uncertainty"}),
        )
        report = assess_risk(current, [], now_us=2_000_000)
        self.assertEqual(report.risk_score, 0.3)
        self.assertTrue(report.risk_factors)
        self.assertGreaterEqual(report.risk_score, 0.0)
        self.assertLessEqual(report.risk_score, 1.0)

    def test_cognitive_pact_reports_missing_concepts(self) -> None:
        snapshot = Snapshot(
            snapshot_id="pact-snapshot", content="idea", author="tester",
            project_context="DAK", timestamp_created=1, timestamp_modified=1,
            metadata={"required_concepts": '["SQLite","WAL"]'},
        )
        violations = verify_pact_implementation(snapshot, "+SQLite initialized")
        self.assertEqual(len(violations), 1)
        self.assertEqual(violations[0].severity, "critical")
        warnings = verify_pact_implementation(
            snapshot, "+SQLite initialized", {"WAL": "Deferred to migration 2"}
        )
        self.assertEqual(warnings[0].severity, "warning")

    def test_temporal_diff_and_svg(self) -> None:
        old = Snapshot(
            snapshot_id="old", content="linear parser lookup", author="tester",
            project_context="DAK", timestamp_created=1, timestamp_modified=1,
            emotional_markers=frozenset({"uncertainty"}),
        )
        new = Snapshot(
            snapshot_id="new", content="linear parser lookup with cache", author="tester",
            project_context="DAK", timestamp_created=2, timestamp_modified=2,
            emotional_markers=frozenset({"confidence"}),
        )
        self.assertGreater(lexical_similarity(old.content, new.content), 0.5)
        changes = analyze_logic_evolution(old, new)
        self.assertTrue(changes)
        self.assertIn("<svg", render_evolution_svg([old, new]))

    def test_lsp_hover_maps_document_line(self) -> None:
        file_path = Path(self.temp.name) / "module.py"
        file_path.write_text("one\ntwo\nthree\nfour\n", encoding="utf-8")
        self.db.capture_snapshot(
            "Parser invariant", "tester", "DAK", metadata={
                "code_file": str(file_path),
                "code_line_start": "3",
                "code_line_end": "4",
            },
        )
        response = handle_hover_request(
            self.db,
            {"textDocument": {"uri": file_path.as_uri()}, "position": {"line": 2, "character": 0}},
        )
        self.assertIsNotNone(response)
        self.assertIn("Parser invariant", response["contents"]["value"])


if __name__ == "__main__":
    unittest.main()
