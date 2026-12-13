"""Shared application workflow for the Ynifed decision archive.

The CLI and desktop are transports over this service; Storage remains the single
persistence owner and the YNI/.ynq/.ynf engines remain separate products.
"""
from __future__ import annotations

from typing import Any

from .domain import ConflictError, NotFoundError, Snapshot, YnifedError
from .storage import Storage

RESULT_SCHEMA = "ynifed.workbench-result.v1"


class WorkbenchError(YnifedError):
    """A stable application-level failure with a machine-readable code."""

    def __init__(self, code: str, message: str) -> None:
        self.code = code
        self.message = message
        super().__init__(f"{code}: {message}")


def _record(snapshot: Snapshot) -> dict[str, Any]:
    return snapshot.to_dict()


def capture_decision(
    storage: Storage,
    content: str,
    author: str,
    project: str = "default",
    emotions: tuple[str, ...] | list[str] = (),
) -> dict[str, Any]:
    try:
        snapshot = storage.capture_snapshot(content, author, project, emotions)
    except ConflictError as exc:
        raise WorkbenchError("YNI-WB-E003", str(exc)) from exc
    except (ValueError, YnifedError) as exc:
        raise WorkbenchError("YNI-WB-E001", str(exc)) from exc
    return {"schema": RESULT_SCHEMA, "ok": True, "operation": "capture",
            "snapshot": snapshot, "record": _record(snapshot)}


def list_decisions(storage: Storage, project: str | None = None) -> dict[str, Any]:
    try:
        snapshots = storage.load_all_snapshots(project)
    except (OSError, ValueError, YnifedError) as exc:
        raise WorkbenchError("YNI-WB-E004", str(exc)) from exc
    return {
        "schema": RESULT_SCHEMA,
        "ok": True,
        "operation": "list",
        "project": project,
        "count": len(snapshots),
        "snapshots": snapshots,
        "records": [_record(item) for item in snapshots],
    }


def load_decision(storage: Storage, snapshot_id: str) -> dict[str, Any]:
    try:
        snapshot = storage.load_snapshot(snapshot_id)
        if snapshot is None:
            raise NotFoundError(f"snapshot not found: {snapshot_id}")
        revisions = storage.revision_history(snapshot_id)
    except NotFoundError as exc:
        raise WorkbenchError("YNI-WB-E002", str(exc)) from exc
    except (OSError, ValueError, YnifedError) as exc:
        raise WorkbenchError("YNI-WB-E004", str(exc)) from exc
    return {"schema": RESULT_SCHEMA, "ok": True, "operation": "show",
            "snapshot": snapshot, "record": _record(snapshot), "revisions": revisions}


def evolve_decision(
    storage: Storage,
    snapshot_id: str,
    content: str,
    expected_version: int,
    emotion: str | None = None,
) -> dict[str, Any]:
    try:
        snapshot = storage.evolve(snapshot_id, content, expected_version, emotion)
    except ConflictError as exc:
        raise WorkbenchError("YNI-WB-E003", str(exc)) from exc
    except NotFoundError as exc:
        raise WorkbenchError("YNI-WB-E002", str(exc)) from exc
    except (OSError, ValueError, YnifedError) as exc:
        raise WorkbenchError("YNI-WB-E001", str(exc)) from exc
    return {"schema": RESULT_SCHEMA, "ok": True, "operation": "evolve",
            "snapshot": snapshot, "record": _record(snapshot)}


__all__ = [
    "RESULT_SCHEMA", "WorkbenchError", "capture_decision", "evolve_decision",
    "list_decisions", "load_decision",
]
