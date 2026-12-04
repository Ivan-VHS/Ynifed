"""Append-only HMAC audit ledger backed by the Ynifed SQLite database.

HMAC requires a shared secret. It is not GPG, a public-key signature, or
non-repudiation: every verifier must possess the same secret key.
"""
from __future__ import annotations

import hashlib
import hmac
import json
from dataclasses import asdict, dataclass
from typing import Any

from .domain import NotFoundError, ValidationError
from .storage import Storage, timestamp_us


@dataclass(frozen=True, slots=True)
class AuditEntry:
    sequence: int
    snapshot_id: str
    signer: str
    signed_at: int
    signature: str
    previous_hash: str
    entry_hash: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class AuditTrail:
    def __init__(self, storage: Storage) -> None:
        self.storage = storage
        with storage._lock:
            storage._connection.executescript("""
                CREATE TABLE IF NOT EXISTS audit_entries (
                    sequence INTEGER PRIMARY KEY AUTOINCREMENT,
                    snapshot_id TEXT NOT NULL,
                    signer TEXT NOT NULL,
                    signed_at INTEGER NOT NULL,
                    payload_json TEXT NOT NULL,
                    signature TEXT NOT NULL,
                    previous_hash TEXT NOT NULL,
                    entry_hash TEXT NOT NULL UNIQUE
                );
                CREATE TRIGGER IF NOT EXISTS audit_entries_no_update
                BEFORE UPDATE ON audit_entries
                BEGIN SELECT RAISE(ABORT, 'audit ledger is append-only'); END;
                CREATE TRIGGER IF NOT EXISTS audit_entries_no_delete
                BEFORE DELETE ON audit_entries
                BEGIN SELECT RAISE(ABORT, 'audit ledger is append-only'); END;
            """)

    @staticmethod
    def _validate_key(key: bytes) -> None:
        if not isinstance(key, bytes) or len(key) < 16:
            raise ValidationError("audit key must contain at least 16 bytes")

    def sign_snapshot(self, snapshot_id: str, signer: str, key: bytes) -> AuditEntry:
        self._validate_key(key)
        if not isinstance(signer, str) or not signer.strip():
            raise ValidationError("signer must be non-empty text")
        snapshot = self.storage.load_snapshot(snapshot_id)
        if snapshot is None:
            raise NotFoundError("snapshot not found: {}".format(snapshot_id))

        signed_at = timestamp_us()
        payload = {
            "snapshot": snapshot.to_dict(),
            "signer": signer.strip(),
            "signed_at": signed_at,
        }
        payload_json = json.dumps(
            payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        )
        signature = hmac.new(key, payload_json.encode("utf-8"), hashlib.sha256).hexdigest()

        with self.storage._transaction() as connection:
            previous_row = connection.execute(
                "SELECT entry_hash FROM audit_entries ORDER BY sequence DESC LIMIT 1"
            ).fetchone()
            previous_hash = previous_row["entry_hash"] if previous_row else ""
            entry_hash = hashlib.sha256(
                (payload_json + "\n" + signature + "\n" + previous_hash).encode("utf-8")
            ).hexdigest()
            cursor = connection.execute(
                """INSERT INTO audit_entries
                   (snapshot_id, signer, signed_at, payload_json, signature, previous_hash, entry_hash)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (snapshot_id, signer.strip(), signed_at, payload_json, signature, previous_hash, entry_hash),
            )
            sequence = int(cursor.lastrowid)
        return AuditEntry(
            sequence, snapshot_id, signer.strip(), signed_at,
            signature, previous_hash, entry_hash
        )

    def verify_chain(self, key: bytes) -> tuple[bool, str]:
        self._validate_key(key)
        with self.storage._lock:
            rows = self.storage._connection.execute(
                "SELECT * FROM audit_entries ORDER BY sequence"
            ).fetchall()
        previous_hash = ""
        for row in rows:
            payload_json = row["payload_json"]
            expected_signature = hmac.new(
                key, payload_json.encode("utf-8"), hashlib.sha256
            ).hexdigest()
            if not hmac.compare_digest(expected_signature, row["signature"]):
                return False, "signature mismatch at audit entry {}".format(row["sequence"])
            if row["previous_hash"] != previous_hash:
                return False, "broken hash link at audit entry {}".format(row["sequence"])
            expected_hash = hashlib.sha256(
                (payload_json + "\n" + row["signature"] + "\n" + previous_hash).encode("utf-8")
            ).hexdigest()
            if not hmac.compare_digest(expected_hash, row["entry_hash"]):
                return False, "entry hash mismatch at audit entry {}".format(row["sequence"])
            previous_hash = row["entry_hash"]
        return True, "verified {} audit entries".format(len(rows))

    def entries(self) -> list[AuditEntry]:
        with self.storage._lock:
            rows = self.storage._connection.execute(
                """SELECT sequence, snapshot_id, signer, signed_at, signature,
                          previous_hash, entry_hash
                   FROM audit_entries ORDER BY sequence"""
            ).fetchall()
        return [AuditEntry(**dict(row)) for row in rows]
