from __future__ import annotations

import unittest

from ynifed.decision_merge import MergeError, merge_snapshots, validate_graph
from ynifed.domain import Branch, Relation, Snapshot


def snapshot(
    identifier: str,
    content: str,
    *,
    modified: int = 20,
    branches: tuple[Branch, ...] = (),
    relations: tuple[Relation, ...] = (),
    metadata: dict[str, str] | None = None,
) -> Snapshot:
    return Snapshot(
        snapshot_id=identifier,
        content=content,
        author="author",
        project_context="project",
        timestamp_created=10,
        timestamp_modified=modified,
        version=1,
        branches=branches,
        relations=relations,
        emotional_markers=frozenset({"focus"}),
        metadata=metadata or {},
    )


class ThreeWayMergeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base = snapshot("base", "original", metadata={"owner": "team"})
        self.left = snapshot("left", "left edit", metadata={"owner": "team", "left": "yes"})
        self.right = snapshot("right", "original", metadata={"owner": "team", "right": "yes"})

    def test_single_side_change_is_merged(self) -> None:
        report = merge_snapshots(self.base, self.left, self.right)
        self.assertTrue(report.ready)
        self.assertTrue(report.clean)
        assert report.merged_snapshot is not None
        self.assertEqual(report.merged_snapshot.content, "left edit")
        self.assertEqual(report.merged_snapshot.metadata["left"], "yes")
        self.assertEqual(report.merged_snapshot.metadata["right"], "yes")

    def test_conflicting_text_edits_block_result(self) -> None:
        right = snapshot("right", "right edit")
        report = merge_snapshots(self.base, self.left, right)
        self.assertFalse(report.ready)
        self.assertEqual([item.path for item in report.conflicts], ["content"])
        self.assertIn("explicit resolution", report.warnings[0])

    def test_conflict_can_choose_left(self) -> None:
        right = snapshot("right", "right edit")
        report = merge_snapshots(self.base, self.left, right,
                                 resolutions={"content": "left"})
        self.assertTrue(report.ready)
        self.assertEqual(report.merged_snapshot.content, "left edit")
        self.assertEqual(report.resolved_paths, ("content",))

    def test_conflict_can_choose_manual_text(self) -> None:
        right = snapshot("right", "right edit")
        report = merge_snapshots(
            self.base, self.left, right,
            resolutions={"content": "a manually reconciled paragraph"},
        )
        self.assertTrue(report.ready)
        self.assertEqual(report.merged_snapshot.content,
                         "a manually reconciled paragraph")

    def test_conflicts_are_field_scoped(self) -> None:
        left = snapshot("left", "left", metadata={"owner": "left"})
        right = snapshot("right", "right", metadata={"owner": "right"})
        report = merge_snapshots(
            self.base, left, right,
            resolutions={"content": "base"},
        )
        self.assertFalse(report.ready)
        self.assertEqual({item.path for item in report.conflicts},
                         {"content", "metadata.owner"})

    def test_independent_branch_additions_are_preserved(self) -> None:
        left_branch = Branch("left-note", "left branch", "not selected", 15)
        right_branch = Branch("right-note", "right branch", "not selected", 16)
        left = snapshot("left", "original", branches=(left_branch,))
        right = snapshot("right", "original", branches=(right_branch,))
        report = merge_snapshots(self.base, left, right)
        self.assertTrue(report.ready)
        self.assertEqual(
            {item.branch_id for item in report.merged_snapshot.branches},
            {"left-note", "right-note"},
        )

    def test_same_branch_id_with_different_edits_conflicts(self) -> None:
        base_branch = Branch("note", "old", "reason", 12)
        left_branch = Branch("note", "left", "reason", 13)
        right_branch = Branch("note", "right", "reason", 14)
        base = snapshot("base", "original", branches=(base_branch,))
        left = snapshot("left", "original", branches=(left_branch,))
        right = snapshot("right", "original", branches=(right_branch,))
        report = merge_snapshots(base, left, right)
        self.assertFalse(report.ready)
        self.assertTrue(any(item.path == "branches.note" for item in report.conflicts))

    def test_manual_text_is_not_accepted_for_branch_object_conflict(self) -> None:
        base_branch = Branch("note", "old", "reason", 12)
        left_branch = Branch("note", "left", "reason", 13)
        right_branch = Branch("note", "right", "reason", 14)
        base = snapshot("base", "original", branches=(base_branch,))
        left = snapshot("left", "original", branches=(left_branch,))
        right = snapshot("right", "original", branches=(right_branch,))
        with self.assertRaises(MergeError):
            merge_snapshots(
                base, left, right,
                resolutions={"branches.note": "manual text is not a Branch record"},
            )
    def test_branch_conflict_can_choose_right(self) -> None:
        base_branch = Branch("note", "old", "reason", 12)
        left_branch = Branch("note", "left", "reason", 13)
        right_branch = Branch("note", "right", "reason", 14)
        base = snapshot("base", "original", branches=(base_branch,))
        left = snapshot("left", "original", branches=(left_branch,))
        right = snapshot("right", "original", branches=(right_branch,))
        report = merge_snapshots(base, left, right,
                                 resolutions={"branches.note": "right"})
        self.assertTrue(report.ready)
        self.assertEqual(report.merged_snapshot.branches[0].content, "right")

    def test_distinct_children_are_required(self) -> None:
        with self.assertRaises(MergeError):
            merge_snapshots(self.base, self.left, self.left)

    def test_inputs_remain_unchanged(self) -> None:
        before = self.left.to_dict()
        merge_snapshots(self.base, self.left, self.right)
        self.assertEqual(self.left.to_dict(), before)

    def test_result_version_advances(self) -> None:
        report = merge_snapshots(self.base, self.left, self.right)
        self.assertEqual(report.merged_snapshot.version, 2)

    def test_relation_graph_rejects_missing_target(self) -> None:
        source = snapshot("source", "value",
                          relations=(Relation("missing", "depends_on"),))
        self.assertIn("missing relation target", validate_graph({"source": source})[0])

    def test_relation_graph_rejects_cycle(self) -> None:
        first = snapshot("first", "value", relations=(Relation("second", "extends"),))
        second = snapshot("second", "value", relations=(Relation("first", "extends"),))
        self.assertTrue(validate_graph({"first": first, "second": second}))

    def test_relation_graph_accepts_acyclic_edges(self) -> None:
        first = snapshot("first", "value", relations=(Relation("second", "depends_on"),))
        second = snapshot("second", "value")
        self.assertEqual(validate_graph({"first": first, "second": second}), ())


if __name__ == "__main__":
    unittest.main()
