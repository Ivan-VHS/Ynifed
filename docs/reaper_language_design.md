# Reaper language integration

Ynifed keeps a Reaper-facing domain contract layer in .rpr files. The application CLI and SQLite persistence adapter remain in Python because the current Reaper implementation does not provide parser-level structs/modules or a stable built-in SQLite host interface.

## Verification boundary

CI performs static source checks on the .rpr files: file presence, relative import target resolution, the canonical emotion and relation vocabularies, and the expected exported CLI contract names. These checks protect the structure and cross-layer vocabulary, but they do not claim to parse or execute Reaper source.

A compatibility investigation against Reaper commit 78d023376fd74ff96badbb76fa57bed53ac0511d found defects in both the parser and runtime:

- parser references MAX_EXPRESSION_DEPTH without defining it;
- parser list-literal handling enters map-key parsing and expects a colon where ordinary list items are used;
- parser refers to Span without importing or defining it;
- runtime constructor references capsule globals that are not initialized;
- builtin registration uses missing helper names and duplicate builtin names;
- system_functions is referenced before the manager is initialized;
- embedded APIs are referenced without an imported namespace.

Attempts to execute or parse Ynifed .rpr sources stop inside these upstream components before the application contracts can be meaningfully verified. Ynifed does not monkey-patch upstream parser/runtime internals or create fake semantics to report a green Reaper execution result.

The Python CLI and SQLite adapter are the executable application layer in this release. Reaper .rpr modules are source-level domain contracts with static consistency checks only; their parsing, runtime execution and a native Reaper application backend remain unverified.

When the upstream parser and runtime are repaired, the next compatibility step is to add real parser and runtime tests for each .rpr module and remove this verification limitation.
