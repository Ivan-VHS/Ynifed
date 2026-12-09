"""Versioned EVSP binary snapshot archive with CRC32 integrity checking.

The file header is little-endian and has a fixed-width ID field. Variable-sized
content is UTF-8; the remaining snapshot fields are canonical UTF-8 JSON.
CRC32 detects accidental corruption and is not a cryptographic signature.
"""
from __future__ import annotations

import json
import os
import struct
import tempfile
import zlib
from pathlib import Path
from typing import Any

from .domain import Branch, Relation, Snapshot, VALID_EMOTIONS, ValidationError

MAGIC = b"EVSP"
FORMAT_VERSION = 1
_HEADER = struct.Struct("<4sB3x32sQQIIIIBI")
_MAX_CONTENT_BYTES = 256 * 1024 * 1024
_MAX_METADATA_BYTES = 256 * 1024 * 1024
_EMOTION_BITS = {name: 1 << index for index, name in enumerate(sorted(VALID_EMOTIONS))}


def encode_evs(snapshot: Snapshot) -> bytes:
    """Serialize one snapshot into a deterministic EVSP v1 byte sequence."""
    try:
        snapshot_id = snapshot.snapshot_id.encode("ascii")
    except UnicodeEncodeError as exc:
        raise ValidationError("EVSP v1 snapshot IDs must be ASCII") from exc
    if not snapshot_id or len(snapshot_id) > 32 or b"\0" in snapshot_id:
        raise ValidationError("EVSP v1 snapshot IDs must contain 1..32 non-NUL ASCII bytes")

    content = snapshot.content.encode("utf-8")
    metadata: dict[str, Any] = {
        "author": snapshot.author,
        "project_context": snapshot.project_context,
        "version": snapshot.version,
        "branches": [item.to_dict() for item in snapshot.branches],
        "relations": [item.to_dict() for item in snapshot.relations],
        "emotional_markers": sorted(snapshot.emotional_markers),
        "metadata": dict(sorted(snapshot.metadata.items())),
    }
    metadata_bytes = json.dumps(metadata, ensure_ascii=False, sort_keys=True,
                                separators=(",", ":")).encode("utf-8")
    if len(content) > _MAX_CONTENT_BYTES or len(metadata_bytes) > _MAX_METADATA_BYTES:
        raise ValidationError("snapshot exceeds EVSP v1 size limits")
    emotion_mask = 0
    for emotion in snapshot.emotional_markers:
        emotion_mask |= _EMOTION_BITS[emotion]
    payload = content + metadata_bytes
    checksum = zlib.crc32(payload) & 0xFFFFFFFF
    header = _HEADER.pack(
        MAGIC, FORMAT_VERSION, snapshot_id.ljust(32, b"\0"),
        snapshot.timestamp_created, snapshot.timestamp_modified,
        len(content), len(metadata_bytes), len(snapshot.branches),
        len(snapshot.relations), emotion_mask, checksum,
    )
    return header + payload


def decode_evs(data: bytes) -> Snapshot:
    """Validate and decode an EVSP v1 archive."""
    if not isinstance(data, (bytes, bytearray, memoryview)):
        raise ValidationError("EVSP data must be bytes")
    raw = bytes(data)
    if len(raw) < _HEADER.size:
        raise ValidationError("truncated EVSP header")
    (magic, version, snapshot_id_raw, created, modified, content_size,
     metadata_size, branch_count, relation_count, emotion_mask, checksum) = _HEADER.unpack_from(raw)
    if magic != MAGIC:
        raise ValidationError("invalid EVSP magic")
    if version != FORMAT_VERSION:
        raise ValidationError(f"unsupported EVSP version: {version}")
    if content_size > _MAX_CONTENT_BYTES or metadata_size > _MAX_METADATA_BYTES:
        raise ValidationError("EVSP payload exceeds configured size limits")
    expected_size = _HEADER.size + content_size + metadata_size
    if len(raw) != expected_size:
        raise ValidationError("EVSP payload length does not match header")
    payload = raw[_HEADER.size:]
    if (zlib.crc32(payload) & 0xFFFFFFFF) != checksum:
        raise ValidationError("EVSP CRC32 checksum mismatch")
    content_bytes = payload[:content_size]
    metadata_bytes = payload[content_size:]
    try:
        snapshot_id = snapshot_id_raw.rstrip(b"\0").decode("ascii")
        if not snapshot_id or "\0" in snapshot_id:
            raise ValidationError("EVSP snapshot ID must be non-empty and contain no NUL")
        content = content_bytes.decode("utf-8")
        metadata = json.loads(metadata_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValidationError("EVSP contains invalid UTF-8 or JSON metadata") from exc
    if not isinstance(metadata, dict):
        raise ValidationError("EVSP metadata root must be an object")
    branches_data = metadata.get("branches", [])
    relations_data = metadata.get("relations", [])
    emotions_data = metadata.get("emotional_markers", [])
    if not isinstance(branches_data, list) or len(branches_data) != branch_count:
        raise ValidationError("EVSP branch count does not match metadata")
    if not isinstance(relations_data, list) or len(relations_data) != relation_count:
        raise ValidationError("EVSP relation count does not match metadata")
    if not isinstance(emotions_data, list):
        raise ValidationError("EVSP emotional markers must be an array")
    expected_mask = 0
    try:
        for emotion in emotions_data:
            expected_mask |= _EMOTION_BITS[emotion]
    except (KeyError, TypeError) as exc:
        raise ValidationError("EVSP contains an unknown emotional marker") from exc
    if expected_mask != emotion_mask:
        raise ValidationError("EVSP emotion mask does not match metadata")

    try:
        branches = tuple(Branch(**item) for item in branches_data)
        relations = tuple(Relation(**item) for item in relations_data)
        return Snapshot(
            snapshot_id=snapshot_id, content=content,
            author=metadata["author"], project_context=metadata["project_context"],
            timestamp_created=created, timestamp_modified=modified,
            version=metadata["version"], branches=branches, relations=relations,
            emotional_markers=frozenset(emotions_data),
            metadata=metadata.get("metadata", {}),
        )
    except (KeyError, TypeError, ValueError) as exc:
        raise ValidationError(f"invalid EVSP snapshot metadata: {exc}") from exc


def write_evs(snapshot: Snapshot, destination: str | Path) -> Path:
    """Write atomically so an interrupted export does not replace a good archive."""
    target = Path(destination).expanduser()
    target.parent.mkdir(parents=True, exist_ok=True)
    data = encode_evs(snapshot)
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{target.name}.", suffix=".tmp", dir=target.parent
    )
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, target)
    finally:
        if temporary.exists():
            temporary.unlink()
    return target


def read_evs(source: str | Path) -> Snapshot:
    return decode_evs(Path(source).expanduser().read_bytes())


def archive_action(
    action: str,
    value: Snapshot | bytes | bytearray | memoryview | str | Path,
    destination: str | Path | None = None,
) -> bytes | Snapshot | Path:
    """Run one complete EVSP archive operation through a single entry point.

    Actions are encode (Snapshot to bytes), decode (bytes to Snapshot),
    read (path to Snapshot), and write (Snapshot plus destination to Path).
    Focused functions remain available for compatibility and lower-level tests.
    """
    if not isinstance(action, str):
        raise TypeError("archive action must be text")
    if action not in {"encode", "decode", "read", "write"}:
        raise ValidationError(f"unsupported archive action: {action!r}")

    if action == "encode":
        if destination is not None:
            raise ValidationError("encode does not accept a destination")
        if not isinstance(value, Snapshot):
            raise ValidationError("encode expects a Snapshot")
        return encode_evs(value)

    if action == "decode":
        if destination is not None:
            raise ValidationError("decode does not accept a destination")
        if not isinstance(value, (bytes, bytearray, memoryview)):
            raise ValidationError("decode expects an EVSP byte buffer")
        return decode_evs(value)

    if action == "read":
        if destination is not None:
            raise ValidationError("read does not accept a destination")
        if not isinstance(value, (str, Path, os.PathLike)):
            raise ValidationError("read expects a filesystem path")
        return read_evs(value)

    if not isinstance(value, Snapshot):
        raise ValidationError("write expects a Snapshot as its value")
    if destination is None:
        raise ValidationError("write requires a destination path")
    if not isinstance(destination, (str, Path, os.PathLike)):
        raise ValidationError("write destination must be a filesystem path")
    return write_evs(value, destination)
