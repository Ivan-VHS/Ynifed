from __future__ import annotations

import unittest

from ynifed.archive import decode_evs, encode_evs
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


if __name__ == "__main__":
    unittest.main()
