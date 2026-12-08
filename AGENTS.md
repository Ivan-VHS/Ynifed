# Ynifed repository engineering agreement

Ynifed is a decision-context archive. Its source of truth is the versioned decision snapshot and temporal relationship model, together with preserved provenance and the durable archive/storage records.

## Scope and ownership

- Keep the product focused on decision snapshots, alternatives, lifecycle, temporal relations, context bindings, audit history and reproducible export.
- Reaper owns domain contracts and workflow semantics; the existing host adapter remains responsible for SQLite, filesystem and Git I/O within the documented compatibility boundary.
- Do not claim that temporal diff, covenant checks or architecture-risk indices are semantic proofs or calibrated probabilities.

## VHS three-workstream routing (mandatory)

Use the [VHS Language Work Router v1](https://github.com/Ivan-VHS/Reaper/blob/main/docs/LANGUAGE_WORK_ROUTER_V1.md) and its [machine-readable registry](https://github.com/Ivan-VHS/Reaper/blob/main/.vhs/language-work-router.v1.json) before every non-trivial cross-repository task.
Read this repository's local `.vhs/workstream-map.v1.json` and validate it with the mirrored `.vhs/workstream-map.v1.schema.json`; local scope refines the central route but never overrides canonical language ownership.

- Classify work as Language Engineering, Hardware & Native Engineering, or Domain & Integration Engineering. Ynifed's primary stream is Domain & Integration Engineering.
- Ynifed is a decision-context archive, not a fifth executable language and not a hardware implementation target. Reaper owns domain/workflow semantics; keep the existing Python adapter limited to documented SQLite, filesystem and Git host I/O.
- Route broad “улучшить железо” implementation work to Pytyliki. Use OPlague only for read-only hardware/driver evidence; use VentuSample only for offline audio/DSP; use Ynifed to preserve decisions, alternatives, provenance and audit context.
- Reaper contract changes must remain within the documented Reaper source modules and be checked against the actual Reaper parser/runtime maturity. Do not infer native execution from static contract tests.
- Preserve snapshot identity, lifecycle, temporal relation constraints, WAL/backup behavior, archive versions and audit-chain continuity. Do not mass-move source files to mirror the three workstream labels.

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


## Ivan=VHS portfolio identity (mandatory)

Use **Ivan=VHS** as the exact visible parent-brand wordmark on first-party repository surfaces. Keep the GitHub owner slug **Ivan-VHS** unchanged in URLs, clone paths, package coordinates and technical identifiers. Use this repository's `assets/ivan-vhs-brand.svg` as the parent lockup and keep the product's own wordmark, palette and task-specific visual grammar intact. Do not replace a product identity with a generic parent logo.

Do not add third-party company logos, promotional attribution banners or assistant-specific identity strings to first-party UI, screenshots, READMEs or product documentation. Provider interoperability, wire-format, SDK, dependency, model and service references may remain only where technically necessary and must be described neutrally and accurately. Preserve all licences, copyrights, upstream notices, vendor dependency attribution and provenance records. Never falsify provider compatibility or imply endorsement.

For visual changes, read the central [Ivan=VHS Portfolio Brand Standard v1](https://github.com/Ivan-VHS/Reaper/blob/brand/ivan-vhs-identity-2026-12-08/docs/IVAN_VHS_BRAND_STANDARD_V1.md), verify local asset references, and retain product-specific design tokens. The README must show the local parent lockup near the project heading and link to the standard.
