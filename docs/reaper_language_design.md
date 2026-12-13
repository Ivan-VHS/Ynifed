# Reaper language integration

Ynifed keeps a Reaper-facing source contract layer in .rpr files. The application CLI and SQLite/filesystem/Git/GPG persistence adapters remain in Python because the current Reaper implementation does not provide a verified parser/runtime path for these sources or a stable built-in SQLite host interface.

## Pact model

A Pact is the named agreement at a component boundary. It covers:

- preconditions: what a caller must provide;
- invariants: properties that remain true for a Snapshot or graph;
- transitions/postconditions: lifecycle and revision steps the operation may perform;
- effects: host capabilities the component is allowed to request;
- resource bounds: archive and input limits.

The current Reaper grammar does not define a native `pact { ... }` construct. The catalog uses the supported source form, `export craft`, in `src/core/pacts.rpr`. Existing focused modules remain the source owners for emotions, relations, lifecycle, graph, CLI commands, audit, IDE mappings, analytics and analysis rules.

## Reaper contract coverage

- `src/core/pacts.rpr` — central Pact catalog for snapshot preconditions/shape, temporal and version invariants, lifecycle/graph transitions, resource budgets, EVSP bounds/header and host-effect declarations;
- `src/core` — snapshot shape, emotions, relations, graph edges and lifecycle transitions;
- `src/analysis` — temporal comparison bounds and architecture-risk score bounds;
- `src/analytics` — aggregate project-signal bounds;
- `src/integrations` — covenant-link and IDE file/line/LSP hover contracts;
- `src/maintenance` — read-only ghost-branch candidate policy;
- `src/security` — audit digest, chain-entry and detached-signature shape;
- `src/cli` — input contracts for capture, branch, relation, timeline, evolve and export.

The focused source modules own their vocabulary. The Pact catalog composes and exposes the boundary-level guarantees without moving SQLite, filesystem, Git, GPG, diff heuristics, hash calculation or EVSP encoding into Reaper.

## Runtime enforcement and effect boundaries

Python remains the current executable host adapter. Domain records reject malformed nested records, invalid metadata, non-integral timestamps/versions, impossible timestamp ordering and invalid lifecycle values. Storage retains transactional validation for missing relation endpoints, cycle prevention, lifecycle transitions and optimistic revision writes. The EVSP decoder checks magic/version, exact lengths, configured bounds, CRC32 and reconstructed Snapshot invariants before returning a record.

The effect catalog names only the capabilities already used by the host adapter: SQLite read/write, filesystem read/write, Git read-only, and GPG sign/verify. It documents the allowed boundary; it is not a sandbox that prevents arbitrary Python code or third-party libraries from accessing other resources. Git branch inventory remains read-only.

## Verification boundary

CI performs static source checks on the .rpr files: file presence, relative import target resolution, canonical vocabularies and expected exported contract names. Python unit/integration tests execute host-side behavior, including invalid and boundary inputs. Contract parity tests do not parse or execute Reaper; they ensure the host invariants and source-level policy remain aligned where the source vocabulary can be checked.

A compatibility investigation against Reaper commit 78d023376fd74ff96badbb76fa57bed53ac0511d found defects in both parser and runtime:

- parser references MAX_EXPRESSION_DEPTH without defining it;
- parser list-literal handling enters map-key parsing and expects a colon where ordinary list items are used;
- parser refers to Span without importing or defining it;
- runtime constructor references capsule globals that are not initialized;
- builtin registration uses missing helper names and duplicate builtin names;
- system_functions is referenced before the manager is initialized;
- embedded APIs are referenced without an imported namespace.

Attempts to execute or parse Ynifed .rpr sources stop inside these upstream components before the application contracts can be meaningfully verified. Ynifed does not monkey-patch upstream parser/runtime internals or create fake semantics to report a green Reaper execution result.

The Python CLI, analysis helpers, EVSP serializer and SQLite adapter are the executable application layer. Reaper .rpr modules are source-level domain contracts with static consistency checks only; their parsing, runtime execution and a native Reaper application backend remain unverified.

The next compatibility gate is real parser and runtime execution of every .rpr module against a pinned, repaired Reaper revision. Only then can CI replace source-level checks with actual contract execution and report runtime-verified Reaper guarantees.


## Reaper-only Nexus application slice (2026-12-13)

The new Ynifed Nexus feature request selects Reaper as the only implementation language for new application/domain/contract/query logic. The first slice lives in `src/catalog/`, `src/contracts/`, `src/query/` and `src/security/secret_metadata.rpr`. A separate workflow pins a specific Reaper revision and exercises the new fixture through the reference interpreter and bytecode VM.

This does not retroactively change the verification status of the older Reaper archive contracts. `tests/test_reaper_contracts.py` remains a source consistency check for that legacy set. The new Nexus fixture is a distinct runtime execution test.

Reaper currently lacks the host APIs required for general directory enumeration and an HTTP/TLS client, and this repository does not provide a Reaper-native SQLite/WAL service. Therefore the current manifest intake is deliberately read-only and normalized. The current NQL module validates/evaluates a plan object; it is not yet a textual NQL parser or SQL adapter. These gaps are tracked in the Nexus stage report and must not be described as completed capabilities.
