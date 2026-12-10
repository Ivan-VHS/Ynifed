"""Transactional SQLite persistence for Ynifed."""

from __future__ import annotations

import hashlib
import json
import sqlite3
import subprocess
import tempfile
import threading
import time
import xml.etree.ElementTree as ET
from contextlib import contextmanager
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Iterator

from .domain import (
    ACYCLIC_RELATION_TYPES, Branch, ConflictError, NotFoundError, Relation, ValidationError,
    Snapshot, YnifedError, lifecycle_transition_valid, new_id, relation_time_valid,
    require_text, validate_emotion, validate_lifecycle_status, validate_relation_type,
)

_SCHEMA = """
CREATE TABLE IF NOT EXISTS schema_migrations (
    version INTEGER PRIMARY KEY,
    applied_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS snapshots (
    snapshot_id TEXT PRIMARY KEY,
    content TEXT NOT NULL CHECK(length(trim(content)) > 0),
    author TEXT NOT NULL CHECK(length(trim(author)) > 0),
    project_context TEXT NOT NULL CHECK(length(trim(project_context)) > 0),
    timestamp_created INTEGER NOT NULL CHECK(timestamp_created >= 0),
    timestamp_modified INTEGER NOT NULL CHECK(timestamp_modified >= timestamp_created),
    version INTEGER NOT NULL DEFAULT 1 CHECK(version >= 1),
    metadata_json TEXT NOT NULL DEFAULT '{}'
);
CREATE TABLE IF NOT EXISTS snapshot_emotions (
    snapshot_id TEXT NOT NULL REFERENCES snapshots(snapshot_id) ON DELETE CASCADE,
    emotion TEXT NOT NULL CHECK(emotion IN (
        'focus', 'frustration', 'breakthrough', 'uncertainty',
        'confidence', 'confusion', 'satisfaction'
    )),
    PRIMARY KEY (snapshot_id, emotion)
);
CREATE TABLE IF NOT EXISTS branches (
    branch_id TEXT PRIMARY KEY,
    snapshot_id TEXT NOT NULL REFERENCES snapshots(snapshot_id) ON DELETE CASCADE,
    content TEXT NOT NULL CHECK(length(trim(content)) > 0),
    rejection_reason TEXT NOT NULL CHECK(length(trim(rejection_reason)) > 0),
    timestamp INTEGER NOT NULL CHECK(timestamp >= 0)
);
CREATE TABLE IF NOT EXISTS relations (
    source_id TEXT NOT NULL REFERENCES snapshots(snapshot_id) ON DELETE CASCADE,
    target_id TEXT NOT NULL REFERENCES snapshots(snapshot_id) ON DELETE CASCADE,
    relation_type TEXT NOT NULL CHECK(relation_type IN (
        'extends', 'depends_on', 'contradicts', 'inspired_by', 'replaces', 'parallel'
    )),
    context_note TEXT NOT NULL DEFAULT '',
    PRIMARY KEY (source_id, target_id, relation_type),
    CHECK(source_id <> target_id)
);
CREATE TABLE IF NOT EXISTS snapshot_revisions (
    snapshot_id TEXT NOT NULL REFERENCES snapshots(snapshot_id) ON DELETE CASCADE,
    version INTEGER NOT NULL CHECK(version >= 1),
    content TEXT NOT NULL,
    timestamp_modified INTEGER NOT NULL CHECK(timestamp_modified >= 0),
    PRIMARY KEY (snapshot_id, version)
);
CREATE INDEX IF NOT EXISTS idx_snapshots_project_time
    ON snapshots(project_context, timestamp_created, snapshot_id);
CREATE INDEX IF NOT EXISTS idx_snapshots_timestamp
    ON snapshots(timestamp_created, snapshot_id);
CREATE INDEX IF NOT EXISTS idx_relations_target ON relations(target_id);
CREATE INDEX IF NOT EXISTS idx_branches_snapshot ON branches(snapshot_id, timestamp);
CREATE TABLE IF NOT EXISTS snapshot_status_events (
    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
    snapshot_id TEXT NOT NULL REFERENCES snapshots(snapshot_id) ON DELETE CASCADE,
    previous_status TEXT NOT NULL,
    new_status TEXT NOT NULL,
    reason TEXT NOT NULL DEFAULT '',
    timestamp INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_status_snapshot_time
    ON snapshot_status_events(snapshot_id, timestamp);
CREATE TABLE IF NOT EXISTS snapshot_contexts (
    snapshot_id TEXT NOT NULL REFERENCES snapshots(snapshot_id) ON DELETE CASCADE,
    file_path TEXT NOT NULL,
    start_line INTEGER NOT NULL CHECK(start_line >= 1),
    end_line INTEGER NOT NULL CHECK(end_line >= start_line),
    context_kind TEXT NOT NULL DEFAULT 'decision',
    PRIMARY KEY(snapshot_id, file_path, start_line, end_line)
);
CREATE INDEX IF NOT EXISTS idx_snapshot_context_file_line
    ON snapshot_contexts(file_path, start_line, end_line);
CREATE TABLE IF NOT EXISTS audit_entries (
    sequence INTEGER PRIMARY KEY AUTOINCREMENT,
    snapshot_id TEXT NOT NULL,
    snapshot_version INTEGER NOT NULL CHECK(snapshot_version >= 1),
    payload_json TEXT NOT NULL,
    payload_sha256 TEXT NOT NULL,
    previous_hash TEXT NOT NULL,
    entry_hash TEXT NOT NULL UNIQUE,
    created_at INTEGER NOT NULL,
    UNIQUE(snapshot_id, snapshot_version, payload_sha256)
);
CREATE TABLE IF NOT EXISTS audit_signatures (
    sequence INTEGER NOT NULL REFERENCES audit_entries(sequence) ON DELETE CASCADE,
    signer_key_id TEXT NOT NULL,
    signature_armored TEXT NOT NULL,
    created_at INTEGER NOT NULL,
    PRIMARY KEY(sequence, signer_key_id)
);
CREATE INDEX IF NOT EXISTS idx_audit_signatures_sequence ON audit_signatures(sequence);
"""


def timestamp_us() -> int:
    return time.time_ns() // 1_000


class Storage:
    """Serialized SQLite unit-of-work with foreign keys and WAL enabled."""

    def __init__(self, path: str | Path = "ynifed.db") -> None:
        self.path = str(path)
        if self.path != ":memory:":
            Path(self.path).expanduser().resolve().parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._connection = sqlite3.connect(
            self.path, timeout=15.0, isolation_level=None, check_same_thread=False
        )
        self._connection.row_factory = sqlite3.Row
        self._connection.execute("PRAGMA foreign_keys = ON")
        self._connection.execute("PRAGMA busy_timeout = 15000")
        if self.path != ":memory:":
            self._connection.execute("PRAGMA journal_mode = WAL")
            self._connection.execute("PRAGMA synchronous = FULL")
        self._connection.executescript(_SCHEMA)
        self._connection.execute(
            "INSERT OR IGNORE INTO schema_migrations(version, applied_at) VALUES(1, ?)",
            (timestamp_us(),),
        )
        self._connection.execute(
            "INSERT OR IGNORE INTO schema_migrations(version, applied_at) VALUES(2, ?)",
            (timestamp_us(),),
        )
        self._connection.execute(
            "INSERT OR IGNORE INTO schema_migrations(version, applied_at) VALUES(3, ?)",
            (timestamp_us(),),
        )

    def __enter__(self) -> "Storage":
        return self

    def __exit__(self, exc_type: object, exc: object, traceback: object) -> None:
        self.close()

    def close(self) -> None:
        with self._lock:
            self._connection.close()

    @contextmanager
    def _transaction(self) -> Iterator[sqlite3.Connection]:
        with self._lock:
            self._connection.execute("BEGIN IMMEDIATE")
            try:
                yield self._connection
                self._connection.commit()
            except BaseException:
                # COMMIT can fail too (for example, a deferred foreign-key
                # violation). Roll back any still-open transaction so the
                # connection remains usable for the next unit of work.
                if self._connection.in_transaction:
                    self._connection.rollback()
                raise

    def capture_snapshot(
        self,
        content: str,
        author: str,
        project_context: str = "default",
        emotions: tuple[str, ...] | list[str] = (),
        metadata: dict[str, str] | None = None,
    ) -> Snapshot:
        content = require_text(content, "content")
        author = require_text(author, "author")
        project_context = require_text(project_context, "project_context")
        normalized_emotions = sorted({validate_emotion(value) for value in emotions})
        metadata = dict(metadata or {})
        metadata.setdefault("lifecycle_status", "proposed")
        if not all(isinstance(k, str) and isinstance(v, str) for k, v in metadata.items()):
            raise ValueError("metadata must contain string keys and values")
        validate_lifecycle_status(metadata["lifecycle_status"])
        now = timestamp_us()
        snapshot_id = new_id()
        with self._transaction() as conn:
            conn.execute(
                """INSERT INTO snapshots
                   (snapshot_id, content, author, project_context, timestamp_created,
                    timestamp_modified, version, metadata_json)
                   VALUES (?, ?, ?, ?, ?, ?, 1, ?)""",
                (snapshot_id, content, author, project_context, now, now,
                 json.dumps(metadata, ensure_ascii=False, sort_keys=True)),
            )
            conn.execute(
                "INSERT INTO snapshot_revisions(snapshot_id, version, content, timestamp_modified) VALUES(?, 1, ?, ?)",
                (snapshot_id, content, now),
            )
            conn.executemany(
                "INSERT INTO snapshot_emotions(snapshot_id, emotion) VALUES(?, ?)",
                [(snapshot_id, value) for value in normalized_emotions],
            )
        snapshot = self.load_snapshot(snapshot_id)
        if snapshot is None:
            raise YnifedError("snapshot was committed but could not be reloaded")
        return snapshot

    def _load_snapshot(self, conn: sqlite3.Connection, snapshot_id: str) -> Snapshot | None:
        row = conn.execute(
            "SELECT * FROM snapshots WHERE snapshot_id = ?", (snapshot_id,)
        ).fetchone()
        if row is None:
            return None
        branch_rows = conn.execute(
            """SELECT branch_id, content, rejection_reason, timestamp
               FROM branches WHERE snapshot_id = ? ORDER BY timestamp, branch_id""",
            (snapshot_id,),
        ).fetchall()
        relation_rows = conn.execute(
            """SELECT target_id, relation_type, context_note
               FROM relations WHERE source_id = ? ORDER BY relation_type, target_id""",
            (snapshot_id,),
        ).fetchall()
        emotion_rows = conn.execute(
            "SELECT emotion FROM snapshot_emotions WHERE snapshot_id = ? ORDER BY emotion",
            (snapshot_id,),
        ).fetchall()
        return Snapshot(
            snapshot_id=row["snapshot_id"],
            content=row["content"],
            author=row["author"],
            project_context=row["project_context"],
            timestamp_created=row["timestamp_created"],
            timestamp_modified=row["timestamp_modified"],
            version=row["version"],
            branches=tuple(Branch(**dict(item)) for item in branch_rows),
            relations=tuple(Relation(**dict(item)) for item in relation_rows),
            emotional_markers=frozenset(item["emotion"] for item in emotion_rows),
            metadata=json.loads(row["metadata_json"]),
        )

    def load_snapshot(self, snapshot_id: str) -> Snapshot | None:
        with self._lock:
            return self._load_snapshot(self._connection, snapshot_id)

    def load_all_snapshots(self, project_context: str | None = None) -> list[Snapshot]:
        with self._lock:
            if project_context is None:
                rows = self._connection.execute(
                    "SELECT snapshot_id FROM snapshots ORDER BY timestamp_created, snapshot_id"
                ).fetchall()
            else:
                rows = self._connection.execute(
                    """SELECT snapshot_id FROM snapshots WHERE project_context = ?
                       ORDER BY timestamp_created, snapshot_id""",
                    (project_context,),
                ).fetchall()
            return [
                item for row in rows
                if (item := self._load_snapshot(self._connection, row["snapshot_id"])) is not None
            ]

    def add_branch(self, snapshot_id: str, content: str, rejection_reason: str) -> Branch:
        content = require_text(content, "content")
        rejection_reason = require_text(rejection_reason, "rejection_reason")
        branch = Branch(new_id(), content, rejection_reason, timestamp_us())
        with self._transaction() as conn:
            row = conn.execute(
                "SELECT timestamp_modified FROM snapshots WHERE snapshot_id = ?", (snapshot_id,)
            ).fetchone()
            if row is None:
                raise NotFoundError(f"snapshot not found: {snapshot_id}")
            conn.execute(
                """INSERT INTO branches(branch_id, snapshot_id, content, rejection_reason, timestamp)
                   VALUES(?, ?, ?, ?, ?)""",
                (branch.branch_id, snapshot_id, content, rejection_reason, branch.timestamp),
            )
            modified = max(timestamp_us(), row["timestamp_modified"] + 1)
            conn.execute(
                "UPDATE snapshots SET timestamp_modified = ? WHERE snapshot_id = ?",
                (modified, snapshot_id),
            )
        return branch

    def _would_create_cycle(
        self, conn: sqlite3.Connection, start_id: str, goal_id: str
    ) -> bool:
        pending = [start_id]
        visited: set[str] = set()
        while pending:
            current = pending.pop()
            if current == goal_id:
                return True
            if current in visited:
                continue
            visited.add(current)
            rows = conn.execute(
                """SELECT target_id FROM relations WHERE source_id = ?
                   AND relation_type IN ('extends', 'depends_on')""",
                (current,),
            ).fetchall()
            pending.extend(row["target_id"] for row in rows if row["target_id"] not in visited)
        return False

    def add_relation(
        self, source_id: str, target_id: str, relation_type: str, context_note: str = ""
    ) -> Relation:
        relation_type = validate_relation_type(relation_type)
        if not isinstance(context_note, str):
            raise ValueError("context_note must be text")
        if source_id == target_id:
            raise ValidationError("a snapshot cannot be related to itself")
        with self._transaction() as conn:
            source = conn.execute(
                "SELECT timestamp_created FROM snapshots WHERE snapshot_id = ?", (source_id,)
            ).fetchone()
            target = conn.execute(
                "SELECT timestamp_created FROM snapshots WHERE snapshot_id = ?", (target_id,)
            ).fetchone()
            if source is None:
                raise NotFoundError(f"source snapshot not found: {source_id}")
            if target is None:
                raise NotFoundError(f"target snapshot not found: {target_id}")
            if not relation_time_valid(source["timestamp_created"], target["timestamp_created"], relation_type):
                raise ValidationError(
                    f"relation {relation_type!r} requires target timestamp <= source timestamp"
                )
            if relation_type in ACYCLIC_RELATION_TYPES and self._would_create_cycle(conn, target_id, source_id):
                raise ValidationError("relation would create a cycle in the evolution/dependency graph")
            conn.execute(
                """INSERT INTO relations(source_id, target_id, relation_type, context_note)
                   VALUES(?, ?, ?, ?)""",
                (source_id, target_id, relation_type, context_note),
            )
        return Relation(target_id, relation_type, context_note)

    def mark_emotion(self, snapshot_id: str, emotion: str) -> None:
        emotion = validate_emotion(emotion)
        with self._transaction() as conn:
            row = conn.execute(
                "SELECT timestamp_modified FROM snapshots WHERE snapshot_id = ?", (snapshot_id,)
            ).fetchone()
            if row is None:
                raise NotFoundError(f"snapshot not found: {snapshot_id}")
            conn.execute(
                "INSERT OR IGNORE INTO snapshot_emotions(snapshot_id, emotion) VALUES(?, ?)",
                (snapshot_id, emotion),
            )
            conn.execute(
                "UPDATE snapshots SET timestamp_modified = ? WHERE snapshot_id = ?",
                (max(timestamp_us(), row["timestamp_modified"] + 1), snapshot_id),
            )

    def evolve(
        self,
        snapshot_id: str,
        new_content: str,
        expected_version: int | None = None,
        emotion: str | None = None,
    ) -> Snapshot:
        new_content = require_text(new_content, "new_content")
        if emotion is not None:
            emotion = validate_emotion(emotion)
        with self._transaction() as conn:
            row = conn.execute(
                "SELECT version, timestamp_modified FROM snapshots WHERE snapshot_id = ?",
                (snapshot_id,),
            ).fetchone()
            if row is None:
                raise NotFoundError(f"snapshot not found: {snapshot_id}")
            current_version = row["version"]
            if expected_version is not None and expected_version != current_version:
                raise ConflictError(
                    f"snapshot version conflict: expected {expected_version}, current {current_version}"
                )
            next_version = current_version + 1
            modified = max(timestamp_us(), row["timestamp_modified"] + 1)
            conn.execute(
                """UPDATE snapshots SET content = ?, version = ?, timestamp_modified = ?
                   WHERE snapshot_id = ? AND version = ?""",
                (new_content, next_version, modified, snapshot_id, current_version),
            )
            if conn.execute("SELECT changes()").fetchone()[0] != 1:
                raise ConflictError("snapshot changed during update")
            conn.execute(
                """INSERT INTO snapshot_revisions(snapshot_id, version, content, timestamp_modified)
                   VALUES(?, ?, ?, ?)""",
                (snapshot_id, next_version, new_content, modified),
            )
            if emotion is not None:
                conn.execute(
                    "INSERT OR IGNORE INTO snapshot_emotions(snapshot_id, emotion) VALUES(?, ?)",
                    (snapshot_id, emotion),
                )
        snapshot = self.load_snapshot(snapshot_id)
        if snapshot is None:
            raise NotFoundError(f"snapshot not found after update: {snapshot_id}")
        return snapshot

    def revision_history(self, snapshot_id: str) -> list[dict[str, int | str]]:
        with self._lock:
            if self._connection.execute(
                "SELECT 1 FROM snapshots WHERE snapshot_id = ?", (snapshot_id,)
            ).fetchone() is None:
                raise NotFoundError(f"snapshot not found: {snapshot_id}")
            rows = self._connection.execute(
                """SELECT version, content, timestamp_modified
                   FROM snapshot_revisions WHERE snapshot_id = ? ORDER BY version""",
                (snapshot_id,),
            ).fetchall()
            return [dict(row) for row in rows]

    def get_evolution_chain(self, snapshot_id: str) -> list[Snapshot]:
        current = self.load_snapshot(snapshot_id)
        if current is None:
            return []
        chain: list[Snapshot] = []
        visited: set[str] = set()
        while current is not None:
            if current.snapshot_id in visited:
                raise YnifedError("cycle encountered while reading the evolution chain")
            visited.add(current.snapshot_id)
            chain.append(current)
            parent = next(
                (item for item in current.relations if item.relation_type == "extends"),
                None,
            )
            current = self.load_snapshot(parent.target_id) if parent else None
        return list(reversed(chain))

    def remove_snapshot(self, snapshot_id: str) -> None:
        with self._transaction() as conn:
            cursor = conn.execute("DELETE FROM snapshots WHERE snapshot_id = ?", (snapshot_id,))
            if cursor.rowcount == 0:
                raise NotFoundError(f"snapshot not found: {snapshot_id}")

    def statistics(self, project_context: str | None = None) -> dict[str, object]:
        with self._lock:
            where = " WHERE project_context = ?" if project_context is not None else ""
            params = (project_context,) if project_context is not None else ()
            snapshots = self._connection.execute(
                "SELECT count(*) FROM snapshots" + where, params
            ).fetchone()[0]
            if project_context is None:
                branches = self._connection.execute("SELECT count(*) FROM branches").fetchone()[0]
                relations = self._connection.execute("SELECT count(*) FROM relations").fetchone()[0]
            else:
                branches = self._connection.execute(
                    """SELECT count(*) FROM branches WHERE snapshot_id IN
                       (SELECT snapshot_id FROM snapshots WHERE project_context = ?)""",
                    params,
                ).fetchone()[0]
                relations = self._connection.execute(
                    """SELECT count(*) FROM relations WHERE source_id IN
                       (SELECT snapshot_id FROM snapshots WHERE project_context = ?)""",
                    params,
                ).fetchone()[0]
            emotion_rows = self._connection.execute(
                """SELECT e.emotion, count(*) AS total
                   FROM snapshot_emotions e JOIN snapshots s USING(snapshot_id)"""
                + where + " GROUP BY e.emotion ORDER BY e.emotion",
                params,
            ).fetchall()
            return {
                "total_snapshots": snapshots,
                "total_branches": branches,
                "total_relations": relations,
                "emotion_distribution": {row["emotion"]: row["total"] for row in emotion_rows},
            }

    def export_json(self, project_context: str | None = None) -> str:
        snapshots = self.load_all_snapshots(project_context)
        document = {
            "schema": "ynifed.graph/v1",
            "stats": self.statistics(project_context),
            "snapshots": [item.to_dict() for item in snapshots],
        }
        return json.dumps(document, ensure_ascii=False, indent=2, sort_keys=True) + "\n"

    def export_graphml(self, project_context: str | None = None) -> str:
        namespace = "http://graphml.graphdrawing.org/xmlns"
        ET.register_namespace("", namespace)
        tag = lambda name: f"{{{namespace}}}{name}"
        root = ET.Element(tag("graphml"))
        key_specs = [
            ("content", "node"), ("author", "node"), ("project_context", "node"),
            ("timestamp_created", "node"), ("version", "node"), ("emotions", "node"),
            ("relation_type", "edge"), ("context_note", "edge"),
        ]
        for key_id, target in key_specs:
            ET.SubElement(root, tag("key"), {
                "id": key_id, "for": target, "attr.name": key_id, "attr.type": "string"
            })
        graph = ET.SubElement(root, tag("graph"), {"id": "Ynifed", "edgedefault": "directed"})
        snapshots = self.load_all_snapshots(project_context)
        known_ids = {item.snapshot_id for item in snapshots}
        for snap in snapshots:
            node = ET.SubElement(graph, tag("node"), {"id": snap.snapshot_id})
            values = {
                "content": snap.content,
                "author": snap.author,
                "project_context": snap.project_context,
                "timestamp_created": str(snap.timestamp_created),
                "version": str(snap.version),
                "emotions": ",".join(sorted(snap.emotional_markers)),
            }
            for key, value in values.items():
                ET.SubElement(node, tag("data"), {"key": key}).text = value
        edge_index = 0
        for snap in snapshots:
            for relation in snap.relations:
                if relation.target_id not in known_ids:
                    continue
                edge = ET.SubElement(graph, tag("edge"), {
                    "id": f"e{edge_index}", "source": snap.snapshot_id, "target": relation.target_id
                })
                edge_index += 1
                ET.SubElement(edge, tag("data"), {"key": "relation_type"}).text = relation.relation_type
                ET.SubElement(edge, tag("data"), {"key": "context_note"}).text = relation.context_note
        return ET.tostring(root, encoding="unicode", xml_declaration=True)

    def set_lifecycle_status(self, snapshot_id: str, new_status: str,
                             reason: str = "") -> str:
        """Record a validated decision lifecycle transition."""
        validate_lifecycle_status(new_status)
        if not isinstance(reason, str):
            raise ValidationError("status reason must be text")
        with self._transaction() as conn:
            row = conn.execute(
                "SELECT metadata_json, timestamp_modified FROM snapshots WHERE snapshot_id = ?",
                (snapshot_id,),
            ).fetchone()
            if row is None:
                raise NotFoundError(f"snapshot not found: {snapshot_id}")
            metadata = json.loads(row["metadata_json"] or "{}")
            previous = metadata.get("lifecycle_status", "active")
            if new_status == previous:
                return previous
            if not lifecycle_transition_valid(previous, new_status):
                raise ValidationError(
                    f"invalid lifecycle transition: {previous!r} -> {new_status!r}"
                )
            metadata["lifecycle_status"] = new_status
            conn.execute(
                "UPDATE snapshots SET metadata_json = ?, timestamp_modified = ? WHERE snapshot_id = ?",
                (json.dumps(metadata, ensure_ascii=False, sort_keys=True),
                 max(timestamp_us(), row["timestamp_modified"] + 1), snapshot_id),
            )
            conn.execute(
                """INSERT INTO snapshot_status_events
                   (snapshot_id, previous_status, new_status, reason, timestamp)
                   VALUES (?, ?, ?, ?, ?)""",
                (snapshot_id, previous, new_status, reason, timestamp_us()),
            )
        return new_status

    def get_lifecycle_status(self, snapshot_id: str) -> str | None:
        with self._lock:
            row = self._connection.execute(
                "SELECT metadata_json FROM snapshots WHERE snapshot_id = ?",
                (snapshot_id,),
            ).fetchone()
            if row is None:
                return None
            metadata = json.loads(row["metadata_json"] or "{}")
            return metadata.get("lifecycle_status", "active")

    def lifecycle_history(self, snapshot_id: str) -> list[dict[str, object]]:
        with self._lock:
            if self._connection.execute(
                "SELECT 1 FROM snapshots WHERE snapshot_id = ?", (snapshot_id,)
            ).fetchone() is None:
                raise NotFoundError(f"snapshot not found: {snapshot_id}")
            rows = self._connection.execute(
                """SELECT previous_status, new_status, reason, timestamp
                   FROM snapshot_status_events WHERE snapshot_id = ?
                   ORDER BY timestamp, event_id""",
                (snapshot_id,),
            ).fetchall()
            return [dict(row) for row in rows]

    def bind_context(self, snapshot_id: str, file_path: str, start_line: int,
                     end_line: int, context_kind: str = "decision") -> dict[str, object]:
        """Bind a repository-relative source range to a decision snapshot."""
        if not isinstance(file_path, str):
            raise ValidationError("file_path must be text")
        normalized = file_path.replace("\\", "/")
        parsed = PurePosixPath(normalized)
        windows_path = PureWindowsPath(normalized)
        if (not normalized or parsed.is_absolute() or windows_path.drive
                or any(part in {"", ".", ".."} for part in parsed.parts)):
            raise ValidationError("file_path must be a normalized repository-relative path")
        if not isinstance(start_line, int) or not isinstance(end_line, int):
            raise ValidationError("line bounds must be integers")
        if start_line < 1 or end_line < start_line:
            raise ValidationError("line range must satisfy 1 <= start_line <= end_line")
        if not isinstance(context_kind, str) or not context_kind.strip():
            raise ValidationError("context_kind must be non-empty text")
        with self._transaction() as conn:
            if conn.execute(
                "SELECT 1 FROM snapshots WHERE snapshot_id = ?", (snapshot_id,)
            ).fetchone() is None:
                raise NotFoundError(f"snapshot not found: {snapshot_id}")
            conn.execute(
                """INSERT OR REPLACE INTO snapshot_contexts
                   (snapshot_id, file_path, start_line, end_line, context_kind)
                   VALUES (?, ?, ?, ?, ?)""",
                (snapshot_id, parsed.as_posix(), start_line, end_line, context_kind),
            )
        return {"snapshot_id": snapshot_id, "file_path": parsed.as_posix(),
                "start_line": start_line, "end_line": end_line,
                "context_kind": context_kind}

    def contexts_for_line(self, file_path: str, line: int) -> list[dict[str, object]]:
        if not isinstance(line, int) or line < 1:
            raise ValidationError("line must be a positive integer")
        normalized = PurePosixPath(file_path.replace("\\", "/")).as_posix()
        with self._lock:
            rows = self._connection.execute(
                """SELECT snapshot_id, file_path, start_line, end_line, context_kind
                   FROM snapshot_contexts
                   WHERE file_path = ? AND start_line <= ? AND end_line >= ?
                   ORDER BY start_line, end_line, snapshot_id""",
                (normalized, line, line),
            ).fetchall()
            result: list[dict[str, object]] = []
            for row in rows:
                snapshot = self._load_snapshot(self._connection, row["snapshot_id"])
                if snapshot is not None:
                    result.append({"snapshot": snapshot, "file_path": row["file_path"],
                                   "start_line": row["start_line"], "end_line": row["end_line"],
                                   "context_kind": row["context_kind"]})
            return result

    def seal_snapshot(self, snapshot_id: str) -> dict[str, object]:
        """Append an immutable SHA-256 audit record for the current snapshot revision."""
        import hashlib

        snapshot = self.load_snapshot(snapshot_id)
        if snapshot is None:
            raise NotFoundError(f"snapshot not found: {snapshot_id}")
        payload = {
            "snapshot": snapshot.to_dict(),
            "revisions": self.revision_history(snapshot_id),
            "lifecycle_history": self.lifecycle_history(snapshot_id),
        }
        payload_json = json.dumps(payload, ensure_ascii=False, sort_keys=True,
                                  separators=(",", ":"))
        payload_hash = hashlib.sha256(payload_json.encode("utf-8")).hexdigest()
        created_at = timestamp_us()
        with self._transaction() as conn:
            existing = conn.execute(
                """SELECT sequence, entry_hash FROM audit_entries
                   WHERE snapshot_id = ? AND snapshot_version = ? AND payload_sha256 = ?""",
                (snapshot_id, snapshot.version, payload_hash),
            ).fetchone()
            if existing is not None:
                return {"sequence": existing["sequence"], "snapshot_id": snapshot_id,
                        "snapshot_version": snapshot.version, "payload_sha256": payload_hash,
                        "entry_hash": existing["entry_hash"], "already_sealed": True}
            previous_row = conn.execute(
                "SELECT entry_hash FROM audit_entries ORDER BY sequence DESC LIMIT 1"
            ).fetchone()
            previous_hash = previous_row["entry_hash"] if previous_row else "0" * 64
            sequence = conn.execute(
                "SELECT coalesce(max(sequence), 0) + 1 FROM audit_entries"
            ).fetchone()[0]
            material = (
                f"{sequence}:{snapshot_id}:{snapshot.version}:"
                f"{payload_hash}:{previous_hash}:{created_at}"
            )
            entry_hash = hashlib.sha256(material.encode("utf-8")).hexdigest()
            conn.execute(
                """INSERT INTO audit_entries
                   (sequence, snapshot_id, snapshot_version, payload_json, payload_sha256,
                    previous_hash, entry_hash, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (sequence, snapshot_id, snapshot.version, payload_json, payload_hash,
                 previous_hash, entry_hash, created_at),
            )
        return {"sequence": sequence, "snapshot_id": snapshot_id,
                "snapshot_version": snapshot.version, "payload_sha256": payload_hash,
                "previous_hash": previous_hash, "entry_hash": entry_hash,
                "created_at": created_at}

    def seal_unsealed_snapshots(self, project_context: str | None = None) -> list[dict[str, object]]:
        """Seal each not-yet-sealed snapshot revision in deterministic timeline order."""
        sealed: list[dict[str, object]] = []
        for snapshot in self.load_all_snapshots(project_context):
            result = self.seal_snapshot(snapshot.snapshot_id)
            if not result.get("already_sealed"):
                sealed.append(result)
        return sealed

    def verify_audit_chain(self) -> dict[str, object]:
        """Verify payload digests, entry hashes and previous-hash continuity."""
        import hashlib

        with self._lock:
            rows = self._connection.execute(
                """SELECT sequence, snapshot_id, snapshot_version, payload_json,
                          payload_sha256, previous_hash, entry_hash, created_at
                   FROM audit_entries ORDER BY sequence"""
            ).fetchall()
        previous_hash = "0" * 64
        verified = 0
        for row in rows:
            payload_hash = hashlib.sha256(row["payload_json"].encode("utf-8")).hexdigest()
            material = (
                f"{row['sequence']}:{row['snapshot_id']}:{row['snapshot_version']}:"
                f"{payload_hash}:{previous_hash}:{row['created_at']}"
            )
            entry_hash = hashlib.sha256(material.encode("utf-8")).hexdigest()
            if payload_hash != row["payload_sha256"]:
                return {"valid": False, "entries": len(rows), "verified_entries": verified,
                        "failed_sequence": row["sequence"], "reason": "payload digest mismatch"}
            if row["previous_hash"] != previous_hash:
                return {"valid": False, "entries": len(rows), "verified_entries": verified,
                        "failed_sequence": row["sequence"], "reason": "previous hash mismatch"}
            if row["entry_hash"] != entry_hash:
                return {"valid": False, "entries": len(rows), "verified_entries": verified,
                        "failed_sequence": row["sequence"], "reason": "entry hash mismatch"}
            previous_hash = row["entry_hash"]
            verified += 1
        return {"valid": True, "entries": len(rows), "verified_entries": verified,
                "head_hash": previous_hash}

    def audit_entries(self) -> list[dict[str, object]]:
        with self._lock:
            rows = self._connection.execute(
                """SELECT sequence, snapshot_id, snapshot_version, payload_sha256,
                          previous_hash, entry_hash, created_at
                   FROM audit_entries ORDER BY sequence"""
            ).fetchall()
            return [dict(row) for row in rows]

    def sign_audit_entry(self, sequence: int, signer_key_id: str) -> dict[str, object]:
        """Create an optional ASCII-armored GPG detached signature for one audit record."""
        if not isinstance(sequence, int) or sequence < 1:
            raise ValidationError("audit sequence must be a positive integer")
        signer_key_id = require_text(signer_key_id, "signer_key_id")
        if len(signer_key_id) > 128 or signer_key_id.startswith("-") or any(
            not (char.isalnum() or char in "@._:+-") for char in signer_key_id
        ):
            raise ValidationError("signer_key_id contains unsupported characters")
        with self._lock:
            row = self._connection.execute(
                """SELECT sequence, snapshot_id, snapshot_version, payload_sha256,
                          previous_hash, entry_hash
                   FROM audit_entries WHERE sequence = ?""",
                (sequence,),
            ).fetchone()
            if row is None:
                raise NotFoundError(f"audit entry not found: {sequence}")
            existing = self._connection.execute(
                """SELECT signature_armored, created_at FROM audit_signatures
                   WHERE sequence = ? AND signer_key_id = ?""",
                (sequence, signer_key_id),
            ).fetchone()
        if existing is not None:
            return {"sequence": sequence, "signer_key_id": signer_key_id,
                    "signature_armored": existing["signature_armored"],
                    "created_at": existing["created_at"], "already_signed": True}
        signed_payload = (
            "YNIFED-AUDIT-V1\n"
            f"sequence={row['sequence']}\n"
            f"snapshot_id={row['snapshot_id']}\n"
            f"snapshot_version={row['snapshot_version']}\n"
            f"payload_sha256={row['payload_sha256']}\n"
            f"previous_hash={row['previous_hash']}\n"
            f"entry_hash={row['entry_hash']}\n"
        ).encode("utf-8")
        try:
            result = subprocess.run(
                ["gpg", "--batch", "--yes", "--armor", "--detach-sign",
                 f"--local-user={signer_key_id}", "--output", "-"],
                input=signed_payload, capture_output=True, check=True, timeout=30,
            )
        except FileNotFoundError as exc:
            raise ValidationError("GPG executable was not found; install GnuPG to sign audit entries") from exc
        except subprocess.CalledProcessError as exc:
            detail = (exc.stderr or b"").decode("utf-8", errors="replace").strip()
            raise ValidationError(f"GPG signing failed: {detail or 'no diagnostic output'}") from exc
        except subprocess.TimeoutExpired as exc:
            raise ValidationError("GPG signing timed out after 30 seconds") from exc
        signature = result.stdout.decode("ascii", errors="strict")
        if not signature.startswith("-----BEGIN PGP SIGNATURE-----"):
            raise ValidationError("GPG returned an unexpected detached-signature format")
        created_at = timestamp_us()
        with self._transaction() as conn:
            conn.execute(
                """INSERT OR IGNORE INTO audit_signatures
                   (sequence, signer_key_id, signature_armored, created_at)
                   VALUES (?, ?, ?, ?)""",
                (sequence, signer_key_id, signature, created_at),
            )
            stored = conn.execute(
                """SELECT signature_armored, created_at FROM audit_signatures
                   WHERE sequence = ? AND signer_key_id = ?""",
                (sequence, signer_key_id),
            ).fetchone()
        return {"sequence": sequence, "signer_key_id": signer_key_id,
                "signature_armored": stored["signature_armored"],
                "created_at": stored["created_at"], "already_signed": False}

    def verify_audit_signatures(self) -> dict[str, object]:
        """Verify every stored detached GPG signature against its immutable audit hash."""
        with self._lock:
            rows = self._connection.execute(
                """SELECT s.sequence, s.signer_key_id, s.signature_armored,
                          e.snapshot_id, e.snapshot_version, e.payload_sha256,
                          e.previous_hash, e.entry_hash
                   FROM audit_signatures s
                   JOIN audit_entries e ON e.sequence = s.sequence
                   ORDER BY s.sequence, s.signer_key_id"""
            ).fetchall()
        verified: list[dict[str, object]] = []
        failed: list[dict[str, object]] = []
        for row in rows:
            signed_payload = (
                "YNIFED-AUDIT-V1\n"
                f"sequence={row['sequence']}\n"
                f"snapshot_id={row['snapshot_id']}\n"
                f"snapshot_version={row['snapshot_version']}\n"
                f"payload_sha256={row['payload_sha256']}\n"
                f"previous_hash={row['previous_hash']}\n"
                f"entry_hash={row['entry_hash']}\n"
            ).encode("utf-8")
            try:
                with tempfile.TemporaryDirectory(prefix="ynifed-gpg-") as directory:
                    signature_path = Path(directory) / "audit.asc"
                    payload_path = Path(directory) / "audit.txt"
                    signature_path.write_text(row["signature_armored"], encoding="ascii")
                    payload_path.write_bytes(signed_payload)
                    result = subprocess.run(
                        ["gpg", "--batch", "--verify", str(signature_path), str(payload_path)],
                        capture_output=True, text=True, timeout=30, check=False,
                    )
                if result.returncode == 0:
                    verified.append({"sequence": row["sequence"],
                                     "signer_key_id": row["signer_key_id"]})
                else:
                    failed.append({"sequence": row["sequence"],
                                   "signer_key_id": row["signer_key_id"],
                                   "reason": (result.stderr or result.stdout).strip() or
                                             f"gpg exited with status {result.returncode}"})
            except FileNotFoundError:
                raise ValidationError("GPG executable was not found; install GnuPG to verify signatures")
            except subprocess.TimeoutExpired:
                failed.append({"sequence": row["sequence"],
                               "signer_key_id": row["signer_key_id"],
                               "reason": "GPG verification timed out"})
        return {"valid": not failed, "signature_count": len(rows),
                "verified_count": len(verified), "verified": verified, "failed": failed}

    def audit_signatures(self, sequence: int | None = None) -> list[dict[str, object]]:
        with self._lock:
            if sequence is None:
                rows = self._connection.execute(
                    """SELECT sequence, signer_key_id, signature_armored, created_at
                       FROM audit_signatures ORDER BY sequence, signer_key_id"""
                ).fetchall()
            else:
                rows = self._connection.execute(
                    """SELECT sequence, signer_key_id, signature_armored, created_at
                       FROM audit_signatures WHERE sequence = ? ORDER BY signer_key_id""",
                    (sequence,),
                ).fetchall()
        return [dict(row) for row in rows]

    def backup(self, destination: str | Path) -> Path:
        target_path = Path(destination).expanduser()
        target_path.parent.mkdir(parents=True, exist_ok=True)
        if self.path != ":memory:" and target_path.resolve() == Path(self.path).expanduser().resolve():
            raise ValidationError("backup destination must differ from the active database")
        target = sqlite3.connect(str(target_path))
        try:
            with self._lock:
                self._connection.backup(target)
            result = target.execute("PRAGMA integrity_check").fetchone()[0]
            if result != "ok":
                raise YnifedError(f"backup integrity check failed: {result}")
            target.commit()
        finally:
            target.close()
        return target_path
