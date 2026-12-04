# Reaper language integration

Ynifed targets the current Reaper implemented-v1 grammar. Source files use the .rpr extension and only supported syntax: import, export, make, vary, change, craft, when/otherwise, each, loop while, emit and yield, plus expressions.

The Reaper source modules under src/core and src/cli keep the canonical domain vocabulary and executable validation predicates in the language. The CLI and persistence adapter remain in Python because the current Reaper contract does not provide parser-level structs/modules or a stable built-in SQLite host interface.

The Reaper contract tests live in tests/reaper_contracts.rpr. The CI workflow checks out Reaper at commit 78d023376fd74ff96badbb76fa57bed53ac0511d and runs the file with the actual interpreter. Updating this pin must be a deliberate compatibility change, followed by the full contract suite.

This integration is a verified language-contract layer, not a claim of a self-hosted application or complete native backend.
## Runtime compatibility note

The pinned Reaper Python reference runtime has unresolved optional capsule globals, several helper names referenced before definition, duplicate root-builtin registrations, and a system_functions manager that is referenced before it is initialized. The Ynifed test harness installs fail-closed sentinels for APIs outside the tested contract surface, disables optional capsule persistence, and ignores only duplicate registrations in the root builtin environment. Calling any sentinel API fails explicitly; local/module duplicate declarations retain their normal Reaper error. This shim is test-only and does not modify the Reaper checkout or add capabilities to the production runtime.

The contract suite executes Ynifed domain predicates with the actual pinned Reaper interpreter. It does not verify capsule persistence, unavailable privileged system APIs, or a complete native application backend.
