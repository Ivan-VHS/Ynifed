from __future__ import annotations

import unittest

from ynifed.domain import (
    Branch,
    Relation,
    Snapshot,
    ValidationError,
    relation_time_valid,
)


class ArchiveDomainValidationTests(unittest.TestCase):
    """Regression tests for the retained decision archive's domain boundary."""

    def make_snapshot(self, **overrides: object) -> Snapshot:
        values: dict[str, object] = {
            "snapshot_id": "a" * 32,
            "content": "Decision",
            "author": "tester",
            "project_context": "DAK",
            "timestamp_created": 100,
            "timestamp_modified": 120,
            "version": 2,
            "branches": (),
            "relations": (),
            "emotional_markers": frozenset({"focus"}),
            "metadata": {"lifecycle_status": "active"},
        }
        values.update(overrides)
        return Snapshot(**values)  # type: ignore[arg-type]

    def test_timestamps_and_versions_reject_boolean_values(self) -> None:
        with self.assertRaises(ValidationError):
            self.make_snapshot(timestamp_created=True)
        with self.assertRaises(ValidationError):
            self.make_snapshot(timestamp_modified=False)
        with self.assertRaises(ValidationError):
            self.make_snapshot(version=True)

    def test_timestamp_and_version_bounds_are_strict(self) -> None:
        with self.assertRaises(ValidationError):
            self.make_snapshot(timestamp_created=-1)
        with self.assertRaises(ValidationError):
            self.make_snapshot(timestamp_created=121, timestamp_modified=120)
        with self.assertRaises(ValidationError):
            self.make_snapshot(version=0)

    def test_branch_contract_validates_identity_reason_and_lifetime(self) -> None:
        with self.assertRaises(ValidationError):
            Branch("", "Alternative", "Rejected", 110)
        with self.assertRaises(ValidationError):
            Branch("b" * 32, "Alternative", "", 110)
        with self.assertRaises(ValidationError):
            Branch("b" * 32, "Alternative", "Rejected", True)
        with self.assertRaises(ValidationError):
            self.make_snapshot(
                branches=(Branch("b" * 32, "Alternative", "Rejected", 121),)
            )

    def test_relation_contract_validates_target_kind_and_note(self) -> None:
        with self.assertRaises(ValidationError):
            Relation("", "extends")
        with self.assertRaises(ValidationError):
            Relation("b" * 32, "unknown")
        with self.assertRaises(ValidationError):
            Relation("b" * 32, "extends", 7)  # type: ignore[arg-type]

    def test_snapshot_contract_validates_nested_records_and_metadata(self) -> None:
        with self.assertRaises(ValidationError):
            self.make_snapshot(branches=("not-a-branch",))
        with self.assertRaises(ValidationError):
            self.make_snapshot(relations=("not-a-relation",))
        with self.assertRaises(ValidationError):
            self.make_snapshot(metadata={"revision": 2})
        with self.assertRaises(ValidationError):
            self.make_snapshot(metadata={"lifecycle_status": "unknown"})

    def test_relation_time_contract_rejects_negative_and_boolean_timestamps(self) -> None:
        with self.assertRaises(ValidationError):
            relation_time_valid(True, 1, "parallel")
        with self.assertRaises(ValidationError):
            relation_time_valid(1, -1, "parallel")


if __name__ == "__main__":
    unittest.main()
