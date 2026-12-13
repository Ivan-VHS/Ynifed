# Changelog

## Unreleased

- Added the local knowledge graph, project-specific learning paths, glossary and offline knowledge CLI; the repository-completeness workflow now validates these contracts.

## Unreleased — Native inter-repository language preview

- Added YNI v1, a bounded declarative `.yni` language for repository topology, directed links, typed contracts, evidence maturity and read-only impact traces.
- Added a C11 lexer/parser, semantic validator, resource-bound enforcement and shortest-path tracer.
- Added the canonical six-repository, 30-edge fixture with 15 explicit non-empty-link contracts and three read-only penetration traces.
- Added positive/negative tests for matrix completeness, duplicate edges, 500 MiB resource cap, maturity/transport parity, effect allowlists and read-only trace policy.
- Added native C11 CI validation without changing the existing archive IDs, SQLite schema, WAL, EVSP format or audit history.
- Documented that binary bundle packing, streaming transfer and a full 500 MiB round-trip remain unimplemented.

## 0.3.0-alpha — Ynifed-Core language direction

- Establish Ynifed-Core as an independent contract-first systems language and AOT compiler project.
- Add an initial source lexer, predictive parser, immutable AST and pure scalar contract grammar.
- Add a Z3-backed fail-closed proof slice for requires/ensures, old(), assertions, integer ranges and arithmetic safety.
- Add proof reports bound to the SHA-256 hash of the exact source and record the solver version.
- Retain the previous decision archive as a separate compatibility subsystem, not as the language runtime.
- Document the full language target, proof trust boundary, native backend and bootstrap stages without claiming unfinished features.

## 0.2.0 — Decision archive compatibility subsystem

- Added decision lifecycle states and transition history.
- Added repo-relative file/line mappings for IDE context lookup.
- Added SHA-256 append-only audit records, chain verification and optional GPG detached signatures.
- Added a stdio LSP hover server for source-line decision context.
- Added weekly uncertainty trends and a standalone HTML project-signals dashboard.
- Added SVG maps for deterministic logic evolution.
- Added EVSP v1 binary snapshot archive with CRC32 and atomic writes.
- Added advisory covenant checks, deterministic temporal diff and explainable architecture-risk rules.
- Added read-only Git ghost-branch inventory and aggregate project signal reports.
- Added SQLite schema v3 and expanded CLI, API and capability-boundary documentation.

## 0.1.0 — Initial decision archive

- Added SQLite persistence, CLI workflows, revision history, relationship validation and exports.
- Added tests, build scripts and documentation.
