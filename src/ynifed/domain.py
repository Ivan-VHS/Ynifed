"""Domain records and validation rules for Ynifed."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any
from uuid import uuid4

VALID_EMOTIONS = frozenset({
    "focus", "frustration", "breakthrough", "uncertainty",
    "confidence", "confusion", "satisfaction",
})
VALID_RELATION_TYPES = frozenset({
    "extends", "depends_on", "contradicts", "inspired_by", "replaces", "parallel",
})
ACYCLIC_RELATION_TYPES = frozenset({"extends", "depends_on"})
VALID_LIFECYCLE_STATUSES = frozenset({
    "proposed", "active", "accepted", "abandoned", "superseded",
})
VALID_LIFECYCLE_TRANSITIONS = frozenset({
    ("proposed", "active"), ("proposed", "abandoned"),
    ("active", "accepted"), ("active", "abandoned"), ("active", "superseded"),
    ("accepted", "superseded"),
    ("abandoned", "active"), ("abandoned", "superseded"),
})


class YnifedError(Exception):
    """Base class for expected application errors."""


class ValidationError(YnifedError):
    """Raised when input violates a domain invariant."""


class NotFoundError(YnifedError):
    """Raised when a referenced record does not exist."""


class ConflictError(YnifedError):
    """Raised when a write conflicts with current state."""


def new_id() -> str:
    """Return a collision-resistant opaque identifier."""
    return uuid4().hex


def require_text(value: str, field_name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{field_name} must be a non-empty string")
    return value


def validate_timestamp(value: int, field_name: str) -> int:
    """Require a non-negative integer timestamp; bool is deliberately rejected."""
    if type(value) is not int or value < 0:
        raise ValidationError(f"{field_name} must be a non-negative integer")
    return value


def validate_emotion(emotion: str) -> str:
    emotion = require_text(emotion, "emotion")
    if emotion not in VALID_EMOTIONS:
        allowed = ", ".join(sorted(VALID_EMOTIONS))
        raise ValidationError(f"invalid emotion {emotion!r}; expected one of: {allowed}")
    return emotion


def validate_relation_type(relation_type: str) -> str:
    relation_type = require_text(relation_type, "relation_type")
    if relation_type not in VALID_RELATION_TYPES:
        allowed = ", ".join(sorted(VALID_RELATION_TYPES))
        raise ValidationError(f"invalid relation type {relation_type!r}; expected one of: {allowed}")
    return relation_type


def relation_time_valid(source_timestamp: int, target_timestamp: int, relation_type: str) -> bool:
    """Validate timestamp inputs and chronological constraints for dependent relations."""
    source_timestamp = validate_timestamp(source_timestamp, "source_timestamp")
    target_timestamp = validate_timestamp(target_timestamp, "target_timestamp")
    relation_type = validate_relation_type(relation_type)
    if relation_type in ACYCLIC_RELATION_TYPES:
        return target_timestamp <= source_timestamp
    return True


def validate_lifecycle_status(status: str) -> str:
    status = require_text(status, "lifecycle_status")
    if status not in VALID_LIFECYCLE_STATUSES:
        allowed = ", ".join(sorted(VALID_LIFECYCLE_STATUSES))
        raise ValidationError(f"invalid lifecycle status {status!r}; expected one of: {allowed}")
    return status


def lifecycle_transition_valid(previous: str, next_status: str) -> bool:
    validate_lifecycle_status(previous)
    validate_lifecycle_status(next_status)
    return previous == next_status or (previous, next_status) in VALID_LIFECYCLE_TRANSITIONS


@dataclass(frozen=True, slots=True)
class Branch:
    branch_id: str
    content: str
    rejection_reason: str
    timestamp: int

    def __post_init__(self) -> None:
        require_text(self.branch_id, "branch_id")
        require_text(self.content, "branch_content")
        require_text(self.rejection_reason, "rejection_reason")
        validate_timestamp(self.timestamp, "branch_timestamp")

    def to_dict(self) -> dict[str, Any]:
        return {
            "branch_id": self.branch_id,
            "content": self.content,
            "rejection_reason": self.rejection_reason,
            "timestamp": self.timestamp,
        }


@dataclass(frozen=True, slots=True)
class Relation:
    target_id: str
    relation_type: str
    context_note: str = ""

    def __post_init__(self) -> None:
        require_text(self.target_id, "target_id")
        validate_relation_type(self.relation_type)
        if not isinstance(self.context_note, str):
            raise ValidationError("context_note must be text")

    def to_dict(self) -> dict[str, str]:
        return {
            "target_id": self.target_id,
            "relation_type": self.relation_type,
            "context_note": self.context_note,
        }


@dataclass(frozen=True, slots=True)
class Snapshot:
    snapshot_id: str
    content: str
    author: str
    project_context: str
    timestamp_created: int
    timestamp_modified: int
    version: int = 1
    branches: tuple[Branch, ...] = ()
    relations: tuple[Relation, ...] = ()
    emotional_markers: frozenset[str] = frozenset()
    metadata: dict[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        require_text(self.snapshot_id, "snapshot_id")
        require_text(self.content, "content")
        require_text(self.author, "author")
        require_text(self.project_context, "project_context")

        created = validate_timestamp(self.timestamp_created, "timestamp_created")
        modified = validate_timestamp(self.timestamp_modified, "timestamp_modified")
        if modified < created:
            raise ValidationError("snapshot timestamps are invalid")
        if type(self.version) is not int or self.version < 1:
            raise ValidationError("snapshot version must be a positive integer")

        if not isinstance(self.branches, tuple) or any(
            not isinstance(item, Branch) for item in self.branches
        ):
            raise ValidationError("snapshot branches must be a tuple of Branch records")
        for branch in self.branches:
            if branch.timestamp < created or branch.timestamp > modified:
                raise ValidationError("branch timestamp must fall within the snapshot lifetime")

        if not isinstance(self.relations, tuple) or any(
            not isinstance(item, Relation) for item in self.relations
        ):
            raise ValidationError("snapshot relations must be a tuple of Relation records")

        if not isinstance(self.emotional_markers, (set, frozenset)):
            raise ValidationError("emotional_markers must be a set of valid markers")
        for emotion in self.emotional_markers:
            validate_emotion(emotion)

        if not isinstance(self.metadata, dict) or not all(
            isinstance(key, str) and isinstance(value, str)
            for key, value in self.metadata.items()
        ):
            raise ValidationError("metadata must contain string keys and values")
        if "lifecycle_status" in self.metadata:
            validate_lifecycle_status(self.metadata["lifecycle_status"])

    def to_dict(self) -> dict[str, Any]:
        return {
            "snapshot_id": self.snapshot_id,
            "content": self.content,
            "author": self.author,
            "project_context": self.project_context,
            "timestamp_created": self.timestamp_created,
            "timestamp_modified": self.timestamp_modified,
            "version": self.version,
            "branches": [item.to_dict() for item in self.branches],
            "relations": [item.to_dict() for item in self.relations],
            "emotional_markers": sorted(self.emotional_markers),
            "metadata": dict(sorted(self.metadata.items())),
        }
