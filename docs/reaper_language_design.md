# Reaper language integration

Ynifed targets the current Reaper implemented-v1 grammar. Source files use the .rpr extension and only supported syntax: import, export, make, vary, change, craft, when/otherwise, each, loop while, emit and yield, plus expressions.

The Reaper source modules keep executable validation predicates for the domain and newly added extensions:

- src/core — snapshot shape, emotion markers, relation types and graph edge constraints;
- src/analysis — temporal comparison bounds and architecture-risk score bounds;
- src/analytics — aggregate project-signal bounds;
- src/integrations — covenant-link and IDE file/line contract checks;
- src/maintenance — read-only ghost-branch candidate policy;
- src/security — audit digest shape and entry contract;
- src/cli — input contracts for the command layer.

The Python package remains the host adapter for SQLite, filesystem and Git operations. The current Reaper contract does not provide parser-level structs/modules or a stable built-in SQLite/Git/LSP/GPG host interface. The Reaper contracts do not imply that those host services are implemented inside Reaper or that the complete application has a native Reaper backend.

The Reaper contract tests live in tests/reaper_contracts.rpr. CI checks out Reaper at commit 78d023376fd74ff96badbb76fa57bed53ac0511d and runs the file with the actual interpreter. Updating this pin must be a deliberate compatibility change, followed by the full contract suite.

## Runtime compatibility note

The current pinned Reaper Python reference runtime has an optional capsule-persistence constructor setting that is referenced as a module global without a default. Ynifed's contract tests explicitly set that optional setting to null because capsule storage is outside the contracts under test. The test suite does not modify the Reaper checkout or claim to verify capsule persistence. The Reaper contracts are executed once through the unittest harness; the build script does not launch a second, unshimmed interpreter process.
