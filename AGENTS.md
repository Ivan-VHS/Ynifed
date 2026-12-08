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


## Every user message is a repository implementation task (mandatory)

Treat every incoming user message that expresses a requirement, correction, defect, feature, product decision, UX direction, or engineering feedback as work to be reflected in the relevant authoritative repository during the same task. Do not stop at acknowledgement, analysis, architecture commentary, a roadmap, or a proposed patch in chat.

- Convert feature requests into executable source and regression tests.
- Convert bug reports into reproduction, a regression test, a root-cause fix, and verification.
- Convert architecture and product decisions into enforceable contracts, implementation, and tests.
- Convert explanation/status requests into repository-side diagnostics, queries, validation or reporting code where a useful executable result is warranted.
- Keep documentation/configuration/CI tasks grounded in working scripts, schemas, tests or workflows. Never add decorative stubs merely to force a code change.
- Select the repository and module from the request and this repository's ownership boundaries. Preserve public APIs, ABI, formats, licenses, compatibility and product safety.
- Inspect before editing. Make focused, reviewable changes. Never overwrite unrelated work.
- Run the relevant checks; state exact changed files, commits/PRs, commands and real results. Never invent verification.
- If permissions, missing source or a genuine blocker prevents a repository change, provide the most useful grounded executable artifact and state the blocker explicitly. A chat-only acknowledgement is not task completion.

## Ivan=VHS portfolio identity (mandatory)

The canonical parent wordmark is exactly **Ivan=VHS**. Use the repository's `assets/ivan-vhs-brand.svg` lockup in authored public-facing portfolio surfaces and preserve the shared near-black `#090A0C`, signal-yellow `#FFD400`, warm-white `#F5F2E9`, and muted-grey `#A6A6A6` palette where the parent signature is shown.

- Keep this product's own name, visual symbol, audience, license, scope and maturity claims primary. Ivan=VHS is the portfolio/publisher endorsement, never a product rename.
- Use the exact spelling `Ivan=VHS` in authored UI, artwork, documentation and metadata intended for people.
- Keep `Ivan-VHS` unchanged in GitHub owner names, repository URLs, clone URLs, source provenance and other machine identifiers that require the account namespace.
- Do not introduce third-party vendor marks, assistant/provider names, or external product branding as this project's identity. Describe genuine protocol compatibility neutrally and retain accurate vendor setup/attribution where technically or legally required.
- Do not alter third-party licenses, notices, attribution, trademarks, SDK ownership, or copied/vendor assets in order to make the portfolio look self-authored.
- New product artwork must match the parent palette and engineering-grid language while retaining a distinct product-specific symbol and descriptor.
