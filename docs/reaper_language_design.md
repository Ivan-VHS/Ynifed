# Reaper language integration

Ynifed targets the current Reaper implemented-v1 grammar. Source files use the .rpr extension and only supported syntax: import, export, make, vary, change, craft, when/otherwise, each, loop while, emit and yield, plus expressions.

The Reaper source modules under src/core and src/cli hold the canonical domain vocabulary and validation predicates. The CLI and persistence adapter remain in Python because the current Reaper contract does not provide parser-level structs/modules or a stable built-in SQLite host interface.

## Verification boundary

CI checks every .rpr file with the actual Reaper parser from pinned commit 78d023376fd74ff96badbb76fa57bed53ac0511d. It also verifies that the emotional vocabulary, relation vocabulary and command-specific exported contract functions remain present and consistent with the Python domain.

The pinned parser currently references MAX_EXPRESSION_DEPTH without defining it. The parser test supplies the missing bounded constant (256) in the parser module before parsing; it does not replace tokenizer, parser logic or syntax rules.

CI does not claim to execute the Reaper modules. The pinned reference runtime currently has initialization defects outside the parser: optional capsule globals are unresolved, builtin helpers are referenced before definition, root builtins are registered more than once, the system_functions manager is not initialized before use, and embedded APIs are referenced without an imported namespace. Earlier runtime-test attempts confirmed that the Python/SQLite and CLI test suite remains green but the interpreter stops during initialization before executing any Ynifed .rpr source. The project therefore does not monkey-patch the reference interpreter or add broad fake runtime capabilities just to claim an execution pass.

The Python CLI and SQLite adapter are the executable application layer in this release. The Reaper modules are syntax-checked domain contracts; full runtime execution and a native Reaper backend remain unverified.

Updating the Reaper pin must be a deliberate compatibility change, followed by parser checks and—once upstream runtime initialization is repaired—runtime contract execution.
