# Reaper language integration

Ynifed keeps a Reaper-facing domain contract layer in .rpr files. The application CLI and SQLite persistence adapter remain in Python because the current Reaper implementation does not provide parser-level structs/modules or a stable built-in SQLite host interface.

## Reaper contract coverage

The Reaper source modules define the canonical vocabulary and validation contracts:

- src/core — snapshot shape, emotions, relations, graph edges and lifecycle transitions;
- src/analysis — temporal comparison bounds and architecture-risk score bounds;
- src/analytics — aggregate project-signal bounds;
- src/integrations — covenant-link and IDE file/line/LSP hover contracts;
- src/maintenance — read-only ghost-branch candidate policy;
- src/security — audit digest, chain-entry and detached-signature shape;
- src/cli — input contracts for capture, branch, relation, timeline, evolve and export.

The Reaper source contracts are not the host implementations of SQLite, filesystem operations, Git inspection, diff heuristics, hash calculation or EVSP encoding. Those executable application services reside in the Python host adapter.

## Verification boundary

CI performs static source checks on the .rpr files: file presence, relative import target resolution, the canonical emotion and relation vocabularies, expected exported CLI contract names, and the added extension-contract exports. These checks protect source structure and cross-layer vocabulary, but they do not parse or execute Reaper source.

A compatibility investigation against Reaper commit 78d023376fd74ff96badbb76fa57bed53ac0511d found defects in both parser and runtime:

- parser references MAX_EXPRESSION_DEPTH without defining it;
- parser list-literal handling enters map-key parsing and expects a colon where ordinary list items are used;
- parser refers to Span without importing or defining it;
- runtime constructor references capsule globals that are not initialized;
- builtin registration uses missing helper names and duplicate builtin names;
- system_functions is referenced before the manager is initialized;
- embedded APIs are referenced without an imported namespace.

Attempts to execute or parse Ynifed .rpr sources stop inside these upstream components before the application contracts can be meaningfully verified. Ynifed does not monkey-patch upstream parser/runtime internals or create fake semantics to report a green Reaper execution result.

The Python CLI, analysis helpers, EVSP serializer and SQLite adapter are the executable application layer in this release. Reaper .rpr modules are source-level domain contracts with static consistency checks only; their parsing, runtime execution and a native Reaper application backend remain unverified.

When the upstream parser and runtime are repaired, the next compatibility step is to add real parser and runtime tests for each .rpr module and remove this verification limitation.
