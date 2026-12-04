"""Backend contracts and JSON graph interchange."""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Protocol, runtime_checkable

from .domain import Branch, Relation, Snapshot, ValidationError


@runtime_checkable
class SnapshotBackend(Protocol):
    """Minimum read/write contract shared by snapshot persistence adapters."""

    def load_snapshot(self, snapshot_id: str) -> Snapshot | None: ...
    def load_all_snapshots(self, project_context: str | None = None) -> list[Snapshot]: ...
    def capture_snapshot(
        self, content: str, author: str, project_context: str = "default",
        emotions: tuple[str, ...] | list[str] = (), metadata: dict[str, str] | None = None
    ) -> Snapshot: ...


class JsonGraphBackend:
    """Portable JSON graph reader/writer for interchange and lightweight archives.

    SQLite remains the transactional application backend. JSON persistence is
    intentionally an export/import format, not a concurrent multi-writer store.
    """

    SCHEMA = "ynifed.graph/v1"

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path).expanduser()

    def load_all_snapshots(self, project_context: str | None = None) -> list[Snapshot]:
        if not self.path.exists():
            return []
        document = json.loads(self.path.read_text(encoding="utf-8"))
        if document.get("schema") != self.SCHEMA:
            raise ValidationError("unsupported Ynifed JSON graph schema")
        snapshots = [self._snapshot_from_dict(item) for item in document.get("snapshots", [])]
        if project_context is not None:
            snapshots = [item for item in snapshots if item.project_context == project_context]
        return sorted(snapshots, key=lambda item: (item.timestamp_created, item.snapshot_id))

    def load_snapshot(self, snapshot_id: str) -> Snapshot | None:
        return next(
            (item for item in self.load_all_snapshots() if item.snapshot_id == snapshot_id),
            None,
        )

    def write(self, snapshots: list[Snapshot], stats: dict[str, object] | None = None) -> Path:
        document = {
            "schema": self.SCHEMA,
            "stats": stats or {},
            "snapshots": [item.to_dict() for item in snapshots],
        }
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_name(self.path.name + ".tmp")
        try:
            temporary.write_text(
                json.dumps(document, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
                newline="\n",
            )
            os.replace(temporary, self.path)
        finally:
            if temporary.exists():
                temporary.unlink()
        return self.path

    @staticmethod
    def _snapshot_from_dict(value: dict[str, object]) -> Snapshot:
        branches = tuple(Branch(**item) for item in value.get("branches", []))
        relations = tuple(Relation(**item) for item in value.get("relations", []))
        return Snapshot(
            snapshot_id=str(value["snapshot_id"]),
            content=str(value["content"]),
            author=str(value["author"]),
            project_context=str(value["project_context"]),
            timestamp_created=int(value["timestamp_created"]),
            timestamp_modified=int(value["timestamp_modified"]),
            version=int(value.get("version", 1)),
            branches=branches,
            relations=relations,
            emotional_markers=frozenset(value.get("emotional_markers", [])),
            metadata=dict(value.get("metadata", {})),
        )
