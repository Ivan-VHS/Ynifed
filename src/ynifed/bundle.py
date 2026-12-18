"""Deterministic, content-addressed export bundles for Ynifed snapshots.

A bundle is a ZIP container whose manifest is canonical JSON and whose entries
are existing EVSP records. The outer SHA-256 index detects tampering and
accidental mismatch; it is not a digital signature or proof of authorship.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import tempfile
import zipfile
from dataclasses import dataclass
from typing import Iterable, Sequence

from .archive import decode_evs, encode_evs
from .domain import Snapshot, ValidationError

SCHEMA = "ynifed.snapshot-bundle.v1"
MANIFEST_NAME = "bundle.json"
MAX_SNAPSHOTS = 10_000
MAX_MEMBER_BYTES = 256 * 1024 * 1024
MAX_TOTAL_BYTES = 2 * 1024 * 1024 * 1024
MAX_MANIFEST_BYTES = 16 * 1024 * 1024
_FIXED_ZIP_TIME = (1980, 1, 1, 0, 0, 0)


class BundleError(ValidationError):
    """Bundle is malformed, unsafe, incomplete or fails integrity checks."""


@dataclass(frozen=True, slots=True)
class BundleEntry:
    snapshot_id: str
    path: str
    sha256: str
    byte_size: int
    content_sha256: str

    def to_dict(self) -> dict[str, str | int]:
        return {
            "snapshot_id": self.snapshot_id,
            "path": self.path,
            "sha256": self.sha256,
            "byte_size": self.byte_size,
            "content_sha256": self.content_sha256,
        }


@dataclass(frozen=True, slots=True)
class BundleReport:
    bundle_sha256: str
    snapshots: tuple[Snapshot, ...]
    entries: tuple[BundleEntry, ...]
    total_bytes: int
    warnings: tuple[str, ...] = ()


def _canonical_json(value: object) -> bytes:
    try:
        return json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise BundleError(f"bundle metadata is not canonical JSON: {exc}") from exc


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _valid_digest(value: object) -> bool:
    return (
        isinstance(value, str)
        and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _safe_member_name(value: object) -> str:
    if not isinstance(value, str) or not value or len(value) > 256:
        raise BundleError("bundle member path is empty or too long")
    if "\\" in value or "\x00" in value or value.startswith("/"):
        raise BundleError("bundle member path is not a safe relative POSIX path")
    path = PurePosixPath(value)
    if any(part in {"", ".", ".."} for part in path.parts):
        raise BundleError("bundle member path contains an unsafe component")
    if path.as_posix() != value:
        raise BundleError("bundle member path is not normalized")
    return value


def _zip_info(name: str) -> zipfile.ZipInfo:
    info = zipfile.ZipInfo(filename=name, date_time=_FIXED_ZIP_TIME)
    info.compress_type = zipfile.ZIP_STORED
    info.create_system = 3
    info.external_attr = 0o100644 << 16
    info.flag_bits |= 0x800
    return info


def _snapshot_identity(snapshot: Snapshot) -> tuple[str, str, bytes]:
    encoded = encode_evs(snapshot)
    return snapshot.snapshot_id, _sha256(encoded), encoded


def encode_bundle(snapshots: Iterable[Snapshot]) -> bytes:
    """Encode a sorted, reproducible bundle without touching the filesystem."""
    unique: dict[str, tuple[str, bytes, str]] = {}
    for snapshot in snapshots:
        if not isinstance(snapshot, Snapshot):
            raise BundleError("bundle inputs must be Snapshot instances")
        snapshot_id, digest, encoded = _snapshot_identity(snapshot)
        existing = unique.get(snapshot_id)
        if existing is not None:
            if existing[0] != digest:
                raise BundleError(f"duplicate snapshot id has different content: {snapshot_id}")
            continue
        unique[snapshot_id] = (digest, encoded, _sha256(snapshot.content.encode("utf-8")))
        if len(unique) > MAX_SNAPSHOTS:
            raise BundleError(f"bundle exceeds the {MAX_SNAPSHOTS} snapshot limit")

    if not unique:
        raise BundleError("bundle must contain at least one snapshot")

    entries: list[BundleEntry] = []
    payloads: dict[str, bytes] = {}
    total_bytes = 0
    for snapshot_id in sorted(unique):
        digest, encoded, content_digest = unique[snapshot_id]
        path = f"snapshots/{digest}.evs"
        if len(encoded) > MAX_MEMBER_BYTES:
            raise BundleError(f"snapshot archive exceeds member size limit: {snapshot_id}")
        total_bytes += len(encoded)
        if total_bytes > MAX_TOTAL_BYTES:
            raise BundleError("bundle exceeds total uncompressed byte limit")
        entries.append(BundleEntry(
            snapshot_id=snapshot_id,
            path=path,
            sha256=digest,
            byte_size=len(encoded),
            content_sha256=content_digest,
        ))
        payloads[path] = encoded

    manifest = {
        "schema": SCHEMA,
        "snapshot_count": len(entries),
        "total_bytes": total_bytes,
        "entries": [entry.to_dict() for entry in entries],
    }
    manifest_bytes = _canonical_json(manifest)
    if len(manifest_bytes) > MAX_MANIFEST_BYTES:
        raise BundleError("bundle manifest exceeds the configured metadata limit")

    import io
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, mode="w", allowZip64=True) as archive:
        archive.writestr(_zip_info(MANIFEST_NAME), manifest_bytes)
        for path in sorted(payloads):
            archive.writestr(_zip_info(path), payloads[path])
    return buffer.getvalue()


def decode_bundle(data: bytes | bytearray | memoryview) -> BundleReport:
    """Validate all ZIP entries and EVSP payloads before returning any snapshot."""
    if not isinstance(data, (bytes, bytearray, memoryview)):
        raise BundleError("bundle data must be bytes")
    raw = bytes(data)
    if len(raw) > MAX_TOTAL_BYTES + MAX_MANIFEST_BYTES + 1024 * 1024:
        raise BundleError("compressed bundle exceeds the input size limit")
    bundle_digest = _sha256(raw)

    import io
    snapshots: list[Snapshot] = []
    entries: list[BundleEntry] = []
    total_bytes = 0
    with zipfile.ZipFile(io.BytesIO(raw), mode="r") as archive:
        infos = archive.infolist()
        names = [_safe_member_name(info.filename) for info in infos]
        if len(names) != len(set(names)):
            raise BundleError("bundle contains duplicate member names")
        if names.count(MANIFEST_NAME) != 1:
            raise BundleError("bundle must contain exactly one manifest")
        for info in infos:
            if info.file_size < 0 or info.file_size > MAX_MEMBER_BYTES:
                raise BundleError(f"member exceeds size limit: {info.filename}")
            if info.compress_size < 0:
                raise BundleError(f"member has an invalid compressed size: {info.filename}")
            total_bytes += info.file_size
            if total_bytes > MAX_TOTAL_BYTES + MAX_MANIFEST_BYTES:
                raise BundleError("bundle exceeds total uncompressed size limit")

        manifest_info = archive.getinfo(MANIFEST_NAME)
        if manifest_info.file_size > MAX_MANIFEST_BYTES:
            raise BundleError("bundle manifest exceeds the configured metadata limit")
        try:
            manifest = json.loads(archive.read(manifest_info).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError, zipfile.BadZipFile) as exc:
            raise BundleError(f"bundle manifest cannot be decoded: {exc}") from exc
        if not isinstance(manifest, dict) or manifest.get("schema") != SCHEMA:
            raise BundleError("unsupported bundle schema")
        raw_entries = manifest.get("entries")
        if not isinstance(raw_entries, list) or not raw_entries:
            raise BundleError("bundle manifest entries must be a non-empty array")
        if len(raw_entries) > MAX_SNAPSHOTS:
            raise BundleError("bundle exceeds snapshot count limit")
        if manifest.get("snapshot_count") != len(raw_entries):
            raise BundleError("manifest snapshot count does not match its entry array")

        declared_paths = {MANIFEST_NAME}
        declared_total = 0
        seen_ids: set[str] = set()
        for raw_entry in raw_entries:
            if not isinstance(raw_entry, dict):
                raise BundleError("bundle entry must be an object")
            snapshot_id = raw_entry.get("snapshot_id")
            if not isinstance(snapshot_id, str) or not snapshot_id or len(snapshot_id) > 32:
                raise BundleError("bundle entry has an invalid snapshot identifier")
            if snapshot_id in seen_ids:
                raise BundleError(f"duplicate snapshot identifier: {snapshot_id}")
            seen_ids.add(snapshot_id)
            path = _safe_member_name(raw_entry.get("path"))
            if path in declared_paths:
                raise BundleError(f"duplicate manifest path: {path}")
            declared_paths.add(path)
            digest = raw_entry.get("sha256")
            content_digest = raw_entry.get("content_sha256")
            size = raw_entry.get("byte_size")
            if not _valid_digest(digest) or not _valid_digest(content_digest):
                raise BundleError(f"entry has an invalid SHA-256 digest: {path}")
            if type(size) is not int or size < 0 or size > MAX_MEMBER_BYTES:
                raise BundleError(f"entry has an invalid byte size: {path}")
            if path not in names:
                raise BundleError(f"bundle payload is missing: {path}")
            info = archive.getinfo(path)
            if info.file_size != size:
                raise BundleError(f"entry size mismatch: {path}")
            payload = archive.read(info)
            if _sha256(payload) != digest:
                raise BundleError(f"entry SHA-256 mismatch: {path}")
            try:
                snapshot = decode_evs(payload)
            except ValidationError as exc:
                raise BundleError(f"EVSP validation failed for {path}: {exc}") from exc
            if snapshot.snapshot_id != snapshot_id:
                raise BundleError(f"snapshot identifier mismatch: {path}")
            if _sha256(snapshot.content.encode("utf-8")) != content_digest:
                raise BundleError(f"snapshot content digest mismatch: {path}")
            snapshots.append(snapshot)
            entries.append(BundleEntry(
                snapshot_id=snapshot_id,
                path=path,
                sha256=digest,
                byte_size=size,
                content_sha256=content_digest,
            ))
            declared_total += size

        if set(names) != declared_paths:
            unexpected = sorted(set(names) - declared_paths)
            raise BundleError("bundle contains undeclared payload entries: " + ", ".join(unexpected[:5]))
        if declared_total != manifest.get("total_bytes"):
            raise BundleError("manifest total bytes do not match payload entries")
        snapshots.sort(key=lambda item: item.snapshot_id)
        entries.sort(key=lambda item: item.snapshot_id)
    return BundleReport(
        bundle_sha256=bundle_digest,
        snapshots=tuple(snapshots),
        entries=tuple(entries),
        total_bytes=declared_total,
    )


def write_bundle(destination: str | Path, snapshots: Iterable[Snapshot]) -> str:
    """Atomically replace a bundle and return the committed file SHA-256."""
    path = Path(destination).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    encoded = encode_bundle(snapshots)
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent)
    )
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "wb") as output:
            output.write(encoded)
            output.flush()
            os.fsync(output.fileno())
        os.replace(temporary, path)
    except BaseException:
        try:
            temporary.unlink(missing_ok=True)
        except OSError:
            pass
        raise
    return _sha256(encoded)


def read_bundle(source: str | Path) -> BundleReport:
    """Read a bundle with a bounded file read and full integrity validation."""
    path = Path(source).expanduser()
    try:
        size = path.stat().st_size
        limit = MAX_TOTAL_BYTES + MAX_MANIFEST_BYTES + 1024 * 1024
        if size < 1 or size > limit:
            raise BundleError("bundle file size is outside the configured limits")
        data = path.read_bytes()
    except OSError as exc:
        raise BundleError(f"cannot read bundle: {exc}") from exc
    return decode_bundle(data)
