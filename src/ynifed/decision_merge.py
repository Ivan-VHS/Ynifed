"""Conflict-aware three-way merge for Ynifed decision snapshots.

Merge proposals are explicit. A snapshot is emitted only when every conflict has
a caller-supplied resolution; unresolved alternatives are never silently dropped.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
from typing import Any, Mapping, TypeVar

from .domain import Branch, Relation, Snapshot, ValidationError, VALID_RELATION_TYPES

T = TypeVar("T")


class MergeError(ValueError):
    """Invalid merge inputs, unsupported resolution, or inconsistent result."""


@dataclass(frozen=True, slots=True)
class MergeConflict:
    path: str
    kind: str
    base_value: Any
    left_value: Any
    right_value: Any
    allowed_resolutions: tuple[str, ...] = ("base", "left", "right")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class MergeReport:
    merge_id: str
    base_snapshot_id: str
    left_snapshot_id: str
    right_snapshot_id: str
    merged_snapshot: Snapshot | None
    conflicts: tuple[MergeConflict, ...]
    resolved_paths: tuple[str, ...]
    warnings: tuple[str, ...]

    @property
    def clean(self) -> bool:
        return not self.conflicts

    @property
    def ready(self) -> bool:
        return self.merged_snapshot is not None

    def to_dict(self) -> dict[str, Any]:
        return {
            "merge_id": self.merge_id,
            "base_snapshot_id": self.base_snapshot_id,
            "left_snapshot_id": self.left_snapshot_id,
            "right_snapshot_id": self.right_snapshot_id,
            "ready": self.ready,
            "clean": self.clean,
            "conflicts": [item.to_dict() for item in self.conflicts],
            "resolved_paths": list(self.resolved_paths),
            "warnings": list(self.warnings),
        }


def _canonical(value: Any) -> str:
    try:
        return json.dumps(value, ensure_ascii=False, sort_keys=True,
                          separators=(",", ":"), allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise MergeError("merge values must be canonical JSON") from exc


def _digest(value: Any) -> str:
    return hashlib.sha256(_canonical(value).encode("utf-8")).hexdigest()


def _merge_value(
    path: str,
    base: T,
    left: T,
    right: T,
    resolutions: Mapping[str, Any],
    conflicts: list[MergeConflict],
    resolved_paths: list[str],
) -> T | Any:
    if left == right:
        return left
    if left == base:
        return right
    if right == base:
        return left
    conflict = MergeConflict(
        path, "concurrent_edit",
        {"$missing": True} if base is _MISSING else base,
        {"$missing": True} if left is _MISSING else left,
        {"$missing": True} if right is _MISSING else right,
    )
    conflicts.append(conflict)
    if path not in resolutions:
        return _UNRESOLVED
    choice = resolutions[path]
    if choice == "base":
        resolved_paths.append(path)
        return base
    if choice == "left":
        resolved_paths.append(path)
        return left
    if choice == "right":
        resolved_paths.append(path)
        return right
    # Manual values are permitted only for scalar text and must be explicit.
    if isinstance(choice, str) and choice not in {"base", "left", "right"}:
        if all(value is _MISSING or isinstance(value, str)
               for value in (base, left, right)):
            resolved_paths.append(path)
            return choice
        raise MergeError(f"{path}: manual text resolution is only valid for text fields")
    raise MergeError(f"{path}: resolution must be base, left, right or a manual string")


class _Unresolved:
    pass


_UNRESOLVED = _Unresolved()
_MISSING = object()


def _merge_mapping(
    prefix: str,
    base: Mapping[str, T],
    left: Mapping[str, T],
    right: Mapping[str, T],
    resolutions: Mapping[str, Any],
    conflicts: list[MergeConflict],
    resolved_paths: list[str],
) -> dict[str, T] | None:
    result: dict[str, T] = {}
    keys = sorted(set(base) | set(left) | set(right))
    missing = _MISSING
    for key in keys:
        b = base.get(key, missing)
        l = left.get(key, missing)
        r = right.get(key, missing)
        path = f"{prefix}.{key}"
        value = _merge_value(path, b, l, r, resolutions, conflicts, resolved_paths)
        if value is _UNRESOLVED:
            continue
        if value is not missing:
            result[key] = value
    if any(path.startswith(prefix + ".") and path not in resolved_paths
           for path in (item.path for item in conflicts)):
        return None
    return result


def _relation_map(snapshot: Snapshot) -> dict[str, Relation]:
    return {
        f"{item.relation_type}:{item.target_id}": item
        for item in snapshot.relations
    }


def _branch_map(snapshot: Snapshot) -> dict[str, Branch]:
    return {item.branch_id: item for item in snapshot.branches}


def _relation_cycles(relations: tuple[Relation, ...]) -> tuple[str, ...]:
    graph: dict[str, list[str]] = {}
    for relation in relations:
        if relation.relation_type not in VALID_RELATION_TYPES:
            return ("relation type is not supported",)
        # Cross-snapshot target existence and cycles are validated by validate_graph.
        if relation.target_id == "self":
            return ("self-referential relation is not allowed",)
        graph.setdefault(relation.relation_type, []).append(relation.target_id)
    return ()


def merge_snapshots(
    base: Snapshot,
    left: Snapshot,
    right: Snapshot,
    *,
    resolutions: Mapping[str, Any] | None = None,
) -> MergeReport:
    """Build a merge proposal from a common ancestor and two child snapshots.

    Conflict paths are stable: content, author, project_context, branches.<id>,
    relations.<type>:<target>, emotional_markers, and metadata.<key>. Choosing a
    side resolves only that path. The function never edits its inputs.
    """
    if not all(isinstance(item, Snapshot) for item in (base, left, right)):
        raise MergeError("base, left and right must be Snapshot records")
    if left.snapshot_id == right.snapshot_id:
        raise MergeError("left and right snapshots must have distinct identifiers")
    if base.snapshot_id in {left.snapshot_id, right.snapshot_id}:
        raise MergeError("a merge child must not reuse the base snapshot identifier")
    choices = dict(resolutions or {})
    conflicts: list[MergeConflict] = []
    resolved: list[str] = []
    warnings: list[str] = []

    content = _merge_value("content", base.content, left.content, right.content,
                           choices, conflicts, resolved)
    author = _merge_value("author", base.author, left.author, right.author,
                          choices, conflicts, resolved)
    context = _merge_value("project_context", base.project_context, left.project_context,
                           right.project_context, choices, conflicts, resolved)
    emotions = _merge_value(
        "emotional_markers",
        tuple(sorted(base.emotional_markers)),
        tuple(sorted(left.emotional_markers)),
        tuple(sorted(right.emotional_markers)),
        choices, conflicts, resolved,
    )
    branches = _merge_mapping("branches", _branch_map(base), _branch_map(left),
                              _branch_map(right), choices, conflicts, resolved)
    relations = _merge_mapping("relations", _relation_map(base), _relation_map(left),
                               _relation_map(right), choices, conflicts, resolved)
    metadata = _merge_mapping("metadata", base.metadata, left.metadata, right.metadata,
                              choices, conflicts, resolved)

    if any(value is _UNRESOLVED for value in (content, author, context, emotions)):
        pass
    unresolved = [item.path for item in conflicts if item.path not in resolved]
    if unresolved:
        warnings.append("merge is blocked until every conflict has an explicit resolution")

    merge_identity = {
        "base": base.snapshot_id,
        "left": left.snapshot_id,
        "right": right.snapshot_id,
        "resolutions": {key: choices[key] for key in sorted(choices)},
    }
    merge_id = "merge-" + _digest(merge_identity)[:24]
    merged_snapshot: Snapshot | None = None

    if not unresolved and all(value is not None for value in (branches, relations, metadata)):
        if any(value is _UNRESOLVED for value in (content, author, context, emotions)):
            warnings.append("merge contains unresolved scalar values")
        else:
            assert branches is not None and relations is not None and metadata is not None
            relation_values = tuple(relations[key] for key in sorted(relations))
            branch_values = tuple(branches[key] for key in sorted(branches))
            graph_warnings = _relation_cycles(relation_values)
            if graph_warnings:
                warnings.extend(graph_warnings)
            else:
                created = min(base.timestamp_created, left.timestamp_created, right.timestamp_created)
                modified = max(base.timestamp_modified, left.timestamp_modified, right.timestamp_modified)
                for branch in branch_values:
                    if branch.timestamp < created or branch.timestamp > modified:
                        warnings.append(
                            f"branch {branch.branch_id} falls outside merged snapshot lifetime"
                        )
                if not warnings:
                    merged_snapshot = Snapshot(
                        snapshot_id=merge_id,
                        content=content,
                        author=author,
                        project_context=context,
                        timestamp_created=created,
                        timestamp_modified=modified,
                        version=max(base.version, left.version, right.version) + 1,
                        branches=branch_values,
                        relations=relation_values,
                        emotional_markers=frozenset(emotions),
                        metadata=dict(metadata),
                    )

    return MergeReport(
        merge_id=merge_id,
        base_snapshot_id=base.snapshot_id,
        left_snapshot_id=left.snapshot_id,
        right_snapshot_id=right.snapshot_id,
        merged_snapshot=merged_snapshot,
        conflicts=tuple(conflicts),
        resolved_paths=tuple(sorted(set(resolved))),
        warnings=tuple(dict.fromkeys(warnings)),
    )


def validate_graph(snapshots: Mapping[str, Snapshot]) -> tuple[str, ...]:
    """Validate relation targets and acyclicity across a snapshot graph."""
    if any(key != snapshot.snapshot_id for key, snapshot in snapshots.items()):
        return ("snapshot mapping keys must match snapshot identifiers",)
    graph: dict[str, list[str]] = {key: [] for key in snapshots}
    for snapshot in snapshots.values():
        for relation in snapshot.relations:
            if relation.target_id not in snapshots:
                return (f"{snapshot.snapshot_id}: missing relation target {relation.target_id}",)
            if relation.relation_type in {"extends", "depends_on"}:
                graph[snapshot.snapshot_id].append(relation.target_id)
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(node: str) -> bool:
        if node in visiting:
            return False
        if node in visited:
            return True
        visiting.add(node)
        for child in graph[node]:
            if not visit(child):
                return False
        visiting.remove(node)
        visited.add(node)
        return True

    for node in sorted(graph):
        if not visit(node):
            return (f"acyclic relation cycle detected from {node}",)
    return ()


def export_merge_report(report: MergeReport) -> str:
    """Serialize conflict evidence without embedding arbitrary input snapshot text."""
    return _canonical(report.to_dict())
