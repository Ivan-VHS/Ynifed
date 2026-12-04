# Reaper language integration

Ynifed targets the current Reaper implemented-v1 grammar. Source files use the .rpr extension and only supported syntax: import, export, make, vary, change, craft, when/otherwise, each, loop while, emit and yield, plus expressions.

The Reaper source modules under src/core and src/cli keep the canonical domain vocabulary and executable validation predicates in the language. The CLI and persistence adapter remain in Python because the current Reaper contract does not provide parser-level structs/modules or a stable built-in SQLite host interface.

The Reaper contract tests live in tests/reaper_contracts.rpr. The CI workflow checks out Reaper at commit 78d023376fd74ff96badbb76fa57bed53ac0511d and runs the file with the actual interpreter. Updating this pin must be a deliberate compatibility change, followed by the full contract suite.

This integration is a verified language-contract layer, not a claim of a self-hosted application or complete native backend.
## Runtime compatibility note

The current pinned Reaper Python reference runtime has an optional capsule-persistence constructor setting that is referenced as a module global without a default. Ynifed's contract tests explicitly set that optional setting to null because capsule storage is outside the contracts under test. The test suite does not modify the Reaper checkout or claim to verify capsule persistence. The Reaper contracts are executed once through the unittest harness; the build script does not launch a second, unshimmed interpreter process.
