# Changelog

## Unreleased — Native inter-repository language preview

- Added YNI v1, a bounded declarative \`.yni\` language for repository topology, directed links, typed contracts, evidence maturity and read-only impact traces.
- Added a C11 lexer/parser, semantic validator, resource-bound enforcement and shortest-path tracer.
- Added the canonical six-repository, 30-edge fixture with 15 explicit non-empty-link contracts and three read-only penetration traces.
- Added positive/negative tests for matrix completeness, duplicate edges, 500 MiB resource cap, maturity/transport parity, effect allowlists and read-only trace policy.
- Added native C11 CI validation without changing the existing archive IDs, SQLite schema, WAL, EVSP format or audit history.
- Documented that binary bundle packing, streaming transfer and a full 500 MiB round-trip remain unimplemented.

## Unreleased — Contract-first architecture

- Added a central Reaper Pact catalog for snapshot preconditions, state/revision invariants, lifecycle and graph transitions, archive bounds, resource budgets and declared host effects.
- Strengthened Python domain records with strict timestamp/version types, nested Branch/Relation validation, metadata validation and branch lifetime invariants.
- Added negative and boundary tests for runtime pact enforcement and Reaper source-level pact coverage.
- Documented the distinction between source-level Reaper contracts, executable Python host checks and SQLite/archive integrity barriers.
- Preserved SQLite schema v3, EVSP v1, existing identifiers and the Python host-adapter boundary.

## 0.2.0 — 2026-12-05

- Added decision lifecycle states and transition history.
- Added repo-relative file/line mappings for IDE context lookup.
- Added SHA-256 append-only audit records, chain verification and optional GPG detached signatures.
- Added a stdio LSP hover server for source-line decision context.
- Added weekly uncertainty trends and a standalone HTML project-signals dashboard.
- Added SVG maps for deterministic logic evolution.
- Added EVSP v1 binary snapshot archive with CRC32 and atomic writes.
- Added advisory covenant checks, deterministic temporal diff and explainable architecture-risk rules.
- Added read-only Git ghost-branch inventory and aggregate project signal reports.
- Added Reaper contracts and regression tests for all seven extension domains.
- Added SQLite schema v3 and expanded CLI, API and capability-boundary documentation.
- Clarified that Python remains the host adapter, Reaper contracts are statically checked, and ML/GitHub App/editor-specific extensions are not shipped.

## 0.1.0 — 2026-12-05

- Initial Ynifed repository implementation.
- Added SQLite storage, CLI commands, revision history, relation validation and exports.
- Added Reaper .rpr domain contracts, contract tests, build scripts, documentation and CI/release workflows.
