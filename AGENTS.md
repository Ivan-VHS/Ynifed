# Ynifed repository engineering agreement

Ynifed is a decision-context archive. Its source of truth is the versioned decision snapshot and temporal relationship model, together with preserved provenance and the durable archive/storage records.

## Scope and ownership

- Keep the product focused on decision snapshots, alternatives, lifecycle, temporal relations, context bindings, audit history and reproducible export.
- Reaper owns domain contracts and workflow semantics; the existing host adapter remains responsible for SQLite, filesystem and Git I/O within the documented compatibility boundary.
- Do not claim that temporal diff, covenant checks or architecture-risk indices are semantic proofs or calibrated probabilities.

## Data integrity and lifecycle

- Validate snapshot IDs, relation kinds, lifecycle transitions, timestamps, temporal order and graph-cycle policy before mutation.
- Rejected transitions must not partially alter snapshots or relationships.
- Preserve transaction/WAL behavior, consistent backups, archive versioning and audit-chain continuity. Test interruption/reopen/recovery, malformed archives, tampered records and repeated exports.
- EVSP imports must validate magic/version, lengths, CRC, bounds and trailing-data policy before publishing any restored state.
- Keep hashes, optional signatures and trusted timestamps distinct. Do not imply external timestamp authority unless one is configured and verified.

## Engineering and verification

- Preserve serialized formats and IDs; migrations require versioned compatibility and round-trip fixtures.
- Add positive, negative, boundary, corruption and deterministic replay tests for changed behavior.
- Keep Python/host I/O as the documented compatibility adapter; do not add new third-language product logic or runtime dependencies.
- Record exact commands and results. A successful metadata check is not evidence that the Reaper parser/runtime executed a contract.
- Keep changes focused and reviewable; do not mass-rename or rewrite the archive schema without migration evidence.

## AutoForge ecosystem hardening

Use the [VHS AutoForge Ecosystem Hardening Standard](https://github.com/Ivan-VHS/Reaper/blob/main/docs/AUTOFORGE_ECOSYSTEM_HARDENING_V1.md) as the cross-repository adoption map. Apply the Ynifed section only. Treat its criteria as acceptance gates, not feature claims.
