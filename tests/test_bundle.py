from __future__ import annotations

import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from ynifed.bundle import (
    BundleError,
    decode_bundle,
    encode_bundle,
    read_bundle,
    write_bundle,
)
from ynifed.domain import Snapshot


def make_snapshot(identifier: str, content: str) -> Snapshot:
    return Snapshot(
        identifier,
        content,
        "bundle test",
        "Ynifed",
        100,
        120,
        1,
        metadata={"source": "test", "kind": "decision"},
    )


class BundleTests(unittest.TestCase):
    def setUp(self) -> None:
        self.first = make_snapshot("a" * 32, "First thought")
        self.second = make_snapshot("b" * 32, "Другий знімок")

    def test_single_snapshot_round_trip(self) -> None:
        report = decode_bundle(encode_bundle([self.first]))
        self.assertEqual(report.snapshots, (self.first,))
        self.assertEqual(len(report.bundle_sha256), 64)
        self.assertEqual(len(report.entries), 1)

    def test_multiple_snapshots_are_sorted_and_reproducible(self) -> None:
        first = encode_bundle([self.second, self.first])
        second = encode_bundle([self.first, self.second])
        self.assertEqual(first, second)
        report = decode_bundle(first)
        self.assertEqual(
            tuple(item.snapshot_id for item in report.snapshots),
            ("a" * 32, "b" * 32),
        )

    def test_duplicate_identical_snapshot_is_deduplicated(self) -> None:
        report = decode_bundle(encode_bundle([self.first, self.first]))
        self.assertEqual(len(report.snapshots), 1)

    def test_duplicate_identifier_with_different_payload_is_rejected(self) -> None:
        conflicting = make_snapshot("a" * 32, "A different thought")
        with self.assertRaises(BundleError):
            encode_bundle([self.first, conflicting])

    def test_empty_bundle_is_rejected(self) -> None:
        with self.assertRaises(BundleError):
            encode_bundle([])

    def test_wrong_input_type_is_rejected(self) -> None:
        with self.assertRaises(BundleError):
            encode_bundle([object()])

    def test_truncated_zip_is_rejected(self) -> None:
        encoded = encode_bundle([self.first])
        with self.assertRaises((BundleError, zipfile.BadZipFile)):
            decode_bundle(encoded[:24])

    def test_tampered_payload_is_rejected(self) -> None:
        encoded = encode_bundle([self.first])
        import zipfile
        source = zipfile.ZipFile(io.BytesIO(encoded), "r")
        members = {item.filename: source.read(item.filename) for item in source.infolist()}
        source.close()
        payload_name = next(name for name in members if name.startswith("snapshots/"))
        payload = bytearray(members[payload_name])
        payload[-1] ^= 1
        members[payload_name] = bytes(payload)
        mutated = io.BytesIO()
        with zipfile.ZipFile(mutated, "w", compression=zipfile.ZIP_STORED) as target:
            for name, value in sorted(members.items()):
                target.writestr(name, value)
        with self.assertRaises(BundleError):
            decode_bundle(mutated.getvalue())

    def test_extra_undeclared_member_is_rejected(self) -> None:
        encoded = encode_bundle([self.first])
        source = zipfile.ZipFile(io.BytesIO(encoded), "r")
        members = {item.filename: source.read(item.filename) for item in source.infolist()}
        source.close()
        mutated = io.BytesIO()
        with zipfile.ZipFile(mutated, "w", compression=zipfile.ZIP_STORED) as target:
            for name, value in sorted(members.items()):
                target.writestr(name, value)
            target.writestr("snapshots/unlisted.evs", b"unexpected")
        with self.assertRaises(BundleError):
            decode_bundle(mutated.getvalue())

    def test_manifest_schema_is_required(self) -> None:
        encoded = encode_bundle([self.first])
        source = zipfile.ZipFile(io.BytesIO(encoded), "r")
        members = {item.filename: source.read(item.filename) for item in source.infolist()}
        source.close()
        manifest = json.loads(members["bundle.json"])
        manifest["schema"] = "unknown"
        members["bundle.json"] = json.dumps(manifest).encode("utf-8")
        mutated = io.BytesIO()
        with zipfile.ZipFile(mutated, "w", compression=zipfile.ZIP_STORED) as target:
            for name, value in sorted(members.items()):
                target.writestr(name, value)
        with self.assertRaises(BundleError):
            decode_bundle(mutated.getvalue())

    def test_path_traversal_entry_is_rejected(self) -> None:
        encoded = encode_bundle([self.first])
        source = zipfile.ZipFile(io.BytesIO(encoded), "r")
        members = {item.filename: source.read(item.filename) for item in source.infolist()}
        source.close()
        manifest = json.loads(members["bundle.json"])
        manifest["entries"][0]["path"] = "../outside.evs"
        members["bundle.json"] = json.dumps(manifest).encode("utf-8")
        mutated = io.BytesIO()
        with zipfile.ZipFile(mutated, "w", compression=zipfile.ZIP_STORED) as target:
            for name, value in sorted(members.items()):
                target.writestr(name, value)
        with self.assertRaises(BundleError):
            decode_bundle(mutated.getvalue())

    def test_snapshot_identifier_must_match_payload(self) -> None:
        encoded = encode_bundle([self.first])
        source = zipfile.ZipFile(io.BytesIO(encoded), "r")
        members = {item.filename: source.read(item.filename) for item in source.infolist()}
        source.close()
        manifest = json.loads(members["bundle.json"])
        manifest["entries"][0]["snapshot_id"] = "c" * 32
        members["bundle.json"] = json.dumps(manifest).encode("utf-8")
        mutated = io.BytesIO()
        with zipfile.ZipFile(mutated, "w", compression=zipfile.ZIP_STORED) as target:
            for name, value in sorted(members.items()):
                target.writestr(name, value)
        with self.assertRaises(BundleError):
            decode_bundle(mutated.getvalue())

    def test_write_and_read_bundle_atomically(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "export" / "snapshots.ynb"
            digest = write_bundle(path, [self.first, self.second])
            report = read_bundle(path)
            self.assertEqual(report.bundle_sha256, digest)
            self.assertEqual(len(report.snapshots), 2)
            self.assertTrue(path.is_file())
            self.assertEqual(list(path.parent.glob("*.tmp")), [])

    def test_reader_rejects_missing_file(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            with self.assertRaises(BundleError):
                read_bundle(Path(temporary) / "missing.ynb")

    def test_reader_rejects_empty_file(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "empty.ynb"
            path.write_bytes(b"")
            with self.assertRaises(BundleError):
                read_bundle(path)


if __name__ == "__main__":
    unittest.main()
