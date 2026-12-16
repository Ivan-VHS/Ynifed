from __future__ import annotations

from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "desktop"))

from ynifed_desktop import snapshot_matches_query  # noqa: E402


class DecisionSearchTests(unittest.TestCase):
    def setUp(self) -> None:
        self.snapshot = SimpleNamespace(
            snapshot_id="dec-2026-001",
            project_context="Reaper",
            author="local-user",
            content="Keep the compiler runtime as the behavioural reference.",
            emotional_markers={"focus", "confidence"},
        )

    def test_search_covers_id_project_author_content_and_markers(self) -> None:
        for query in ("dec-2026", "reaper", "local-user", "behavioural", "confidence"):
            with self.subTest(query=query):
                self.assertTrue(snapshot_matches_query(self.snapshot, query))

    def test_search_is_case_insensitive_and_trims_whitespace(self) -> None:
        self.assertTrue(snapshot_matches_query(self.snapshot, "  REAPER  "))
        self.assertTrue(snapshot_matches_query(self.snapshot, "BEHAVIOURAL"))

    def test_empty_search_matches_every_snapshot(self) -> None:
        self.assertTrue(snapshot_matches_query(self.snapshot, "  "))

    def test_unmatched_search_returns_false(self) -> None:
        self.assertFalse(snapshot_matches_query(self.snapshot, "not-in-this-record"))


if __name__ == "__main__":
    unittest.main()
