from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from ynifed.archive import archive_action, decode_evs, encode_evs
from ynifed.domain import Branch, Relation, Snapshot, ValidationError


class ArchiveTests(unittest.TestCase):
    def test_evs_round_trip_preserves_snapshot(self) -> None:
        snap = Snapshot(
            "a" * 32, "A decision with UTF-8: Привіт", "tester", "DAK",
            100, 120, 3,
            (Branch("b" * 32, "old design", "too complex", 110),),
            (Relation("c" * 32, "inspired_by", "related design"),),
            frozenset({"focus", "breakthrough"}),
            {"module": "kernel", "seed": "42"},
        )
        restored = decode_evs(encode_evs(snap))
        self.assertEqual(restored, snap)

    def test_evs_rejects_truncated_payload(self) -> None:
        snap = Snapshot("a" * 32, "idea", "tester", "DAK", 1, 1)
        with self.assertRaises(ValidationError):
            decode_evs(encode_evs(snap)[:-1])

    def test_evs_rejects_checksum_corruption(self) -> None:
        snap = Snapshot("a" * 32, "idea", "tester", "DAK", 1, 1)
        corrupted = bytearray(encode_evs(snap))
        corrupted[-1] ^= 0x01
        with self.assertRaises(ValidationError):
            decode_evs(corrupted)

    def test_evs_rejects_embedded_nul_in_snapshot_id(self) -> None:
        snap = Snapshot("a" * 32, "idea", "tester", "DAK", 1, 1)
        corrupted = bytearray(encode_evs(snap))
        corrupted[9] = 0
        with self.assertRaises(ValidationError):
            decode_evs(corrupted)

    def test_evs_rejects_wrong_magic(self) -> None:
        snap = Snapshot("a" * 32, "idea", "tester", "DAK", 1, 1)
        corrupted = bytearray(encode_evs(snap))
        corrupted[0:4] = b"NOPE"
        with self.assertRaises(ValidationError):
            decode_evs(corrupted)


    def test_archive_action_unifies_memory_and_file_operations(self) -> None:
        snap = Snapshot("d" * 32, "Unified archive action", "tester", "DAK", 10, 12)
        encoded = archive_action("encode", snap)
        self.assertIsInstance(encoded, bytes)
        self.assertEqual(archive_action("decode", encoded), snap)

        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "snapshot.evsp"
            written = archive_action("write", snap, target)
            self.assertEqual(written, target)
            self.assertTrue(target.is_file())
            self.assertEqual(archive_action("read", target), snap)

    def test_archive_action_rejects_unknown_and_malformed_requests(self) -> None:
        snap = Snapshot("e" * 32, "Boundaries", "tester", "DAK", 1, 1)
        cases = (
            ("unknown", snap, None),
            ("encode", snap, Path("unused.evsp")),
            ("decode", snap, None),
            ("read", b"not a path", None),
            ("write", snap, None),
            ("write", b"not a snapshot", Path("unused.evsp")),
        )
        for action, value, destination in cases:
            with self.subTest(action=action, value_type=type(value).__name__):
                with self.assertRaises(ValidationError):
                    archive_action(action, value, destination)


if __name__ == "__main__":
    unittest.main()
