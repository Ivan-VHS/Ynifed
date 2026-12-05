# Ynifed repository engineering agreement

Ynifed is a decision-context archive. Its source of truth is the versioned decision snapshot and temporal relationship model, together with preserved provenance and the durable archive/storage records.

## Scope and ownership

- Keep the product focused on decision snapshots, alternatives, lifecycle, temporal relations, context bindings, audit history and reproducible export.
- Reaper owns domain contracts and workflow semantics; the existing host adapter remains responsible for SQLite, filesystem and Git I/O within the documented compatibility boundary.
- Do not claim that temporal diff, covenant checks or architecture-risk indices are semantic proofs or calibrated probabilities.

## VHS three-workstream routing (mandatory)

Use the [VHS Language Work Router v1.1](https://github.com/Ivan-VHS/Reaper/blob/main/docs/LANGUAGE_WORK_ROUTER_V1.md), its machine-readable registry and this repository's `.vhs/workstream-map.v1.json` before every non-trivial cross-repository task. Validate the local map with `.vhs/workstream-map.v1.schema.json`.

- The three workstreams are Language Engineering, Hardware & Native Engineering, and Domain & Integration Engineering. Ynifed's primary implementation ownership remains Domain & Integration Engineering.
- **Ynifed is the decision-context language track** for snapshots, alternatives, lifecycle, temporal relations, context bindings, provenance and audit history. Its current repository implements the decision archive and host CLI; a dedicated Ynifed grammar/parser/runtime is not yet shipped.
- The `.rpr` source contracts in this repository are Reaper language artifacts statically checked against Reaper conventions. Reaper remains their language owner; they are not evidence of Ynifed or Reaper runtime execution.
- Keep Python limited to the documented SQLite, filesystem and Git host-I/O compatibility adapter. Do not expand it into a new canonical language runtime.
- Route broad “улучшить железо” implementation work to Pytyliki. Use OPlague/OPL only for read-only hardware/driver evidence, Oplag for cloud-oriented declarative resource modelling, and Ventu for syntax/audio-domain work. Ynifed records the decision and evidence; it does not implement hardware access.
- When asked to improve the Ynifed language, first specify a minimal decision-context grammar, temporal semantics and lifecycle rules; then add parser, typed model and conformance only as separately verifiable stages.
- Preserve snapshot identity, lifecycle, temporal relation constraints, WAL/backup behavior, archive versions, provenance and audit-chain continuity. Do not mass-move source files to mirror workstream labels.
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
