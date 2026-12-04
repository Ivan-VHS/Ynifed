from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from ynifed.domain import Relation, Snapshot
from ynifed.insights import (
    aggregate_project_signals, analyze_logic_evolution, assess_architecture_risk,
    evaluate_covenant, inspect_git_branches,
)
from ynifed.storage import Storage


def make_snapshot(snapshot_id: str, content: str, timestamp: int = 1_000_000,
                  emotions: frozenset[str] = frozenset(),
                  relations: tuple[Relation, ...] = (), metadata=None, version: int = 1) -> Snapshot:
    return Snapshot(snapshot_id, content, "tester", "sample", timestamp, timestamp,
                    version, (), relations, emotions, metadata or {})


class InsightsTests(unittest.TestCase):
    def test_covenant_requires_exact_snapshot_link(self) -> None:
        snap = make_snapshot("s1", "Use bounded memory allocator")
        findings = evaluate_covenant(snap, "bounded allocator implementation", "other")
        self.assertEqual(findings[0].code, "snapshot-link-mismatch")
        self.assertEqual(findings[0].severity, "review")
        self.assertNotEqual(findings[0].severity, "blocker")

    def test_covenant_reports_lexical_gap_as_advisory(self) -> None:
        snap = make_snapshot("s1", "Use bounded memory allocator")
        findings = evaluate_covenant(snap, "int main() { return 0; }", "s1")
        self.assertTrue(any(item.severity == "warning" for item in findings))
        self.assertFalse(any(item.severity == "blocker" for item in findings))

    def test_temporal_diff_uses_marker_and_lexical_evidence(self) -> None:
        old = make_snapshot("old", "Use linear symbol lookup",
                            emotions=frozenset({"uncertainty"}))
        new = make_snapshot("new", "Use a hash-based symbol lookup",
                            emotions=frozenset({"confidence"}),
                            relations=(Relation("old", "extends"),))
        result = analyze_logic_evolution(old, new)
        self.assertEqual(result["analysis_method"], "difflib-sequence-matcher")
        self.assertTrue(any(item["type"] == "refinement" for item in result["changes"]))

    def test_project_signals_are_aggregate_only(self) -> None:
        items = [
            make_snapshot("a", "first", emotions=frozenset({"frustration"}),
                          metadata={"module": "parser"}),
            make_snapshot("b", "second", emotions=frozenset({"breakthrough"})),
        ]
        signals = aggregate_project_signals(items, "sample")
        self.assertEqual(signals.total_snapshots, 2)
        self.assertEqual(signals.frustration_ratio, 0.5)
        self.assertEqual(signals.module_frustration, {"parser": 1})
        self.assertIn("not a health or burnout diagnosis", signals.to_dict()["interpretation"])

    def test_risk_assessment_is_bounded_and_labelled_heuristic(self) -> None:
        now = 20_000_000_000_000
        current = make_snapshot("new", "idea", now,
                                emotions=frozenset({"uncertainty"}))
        history = [make_snapshot(str(i), "history", now - 1_000_000) for i in range(6)]
        result = assess_architecture_risk(current, history, now)
        self.assertEqual(result.risk_index, 0.7)
        self.assertEqual(result.risk_level, "moderate")
        self.assertEqual(result.method, "deterministic-rules-v1")

    def test_git_inspection_is_read_only_and_filters_unlinked_stale_branches(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "-C", str(root), "init", "-q", "--initial-branch=main"], check=True)
            subprocess.run(["git", "-C", str(root), "config", "user.email", "test@example.com"], check=True)
            subprocess.run(["git", "-C", str(root), "config", "user.name", "Test"], check=True)
            (root / "README.md").write_text("test", encoding="utf-8")
            env = dict(os.environ, GIT_AUTHOR_DATE="2000-01-01T00:00:00Z",
                       GIT_COMMITTER_DATE="2000-01-01T00:00:00Z")
            subprocess.run(["git", "-C", str(root), "add", "README.md"], check=True)
            subprocess.run(["git", "-C", str(root), "commit", "-q", "-m", "old branch"],
                           env=env, check=True)
            subprocess.run(["git", "-C", str(root), "branch", "stale-unlinked"], check=True)
            subprocess.run(["git", "-C", str(root), "switch", "-q", "-c", "work"], check=True)
            with Storage(":memory:") as db:
                before = subprocess.check_output(["git", "-C", str(root), "branch", "--list"], text=True)
                candidates = inspect_git_branches(root, db, stale_days=90, now_seconds=1_800_000_000)
                after = subprocess.check_output(["git", "-C", str(root), "branch", "--list"], text=True)
            self.assertEqual(before, after)
            self.assertTrue(any(item.branch_name == "stale-unlinked" for item in candidates))
            self.assertFalse(any(item.branch_name == "main" for item in candidates))
            self.assertFalse(any(item.branch_name == "work" for item in candidates))
            protected_candidates = inspect_git_branches(
                root, db, stale_days=90, now_seconds=1_800_000_000,
                protected_branches=["stale-unlinked"],
            )
            self.assertFalse(any(item.branch_name == "stale-unlinked"
                                 for item in protected_candidates))


if __name__ == "__main__":
    unittest.main()
