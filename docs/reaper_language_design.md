# Reaper language integration

Ynifed keeps its canonical domain predicates in .rpr files under src/core and src/cli. These files use the supported Reaper language subset and are treated as source-level domain contracts.

The application CLI and SQLite persistence adapter run on the Python 3.10+ reference runtime. The current Reaper interpreter does not expose the full filesystem/database host surface required for this application, and its pinned reference build currently has unresolved builtin registrations during interpreter initialization. For that reason, 1.0.0 does not claim that the .rpr files are executed by the native runtime or that the application is self-hosted.

CI performs deterministic source validation of the .rpr contract layer: all relative imports must resolve, all expected public predicates must be exported, the test contract may only call predicates that actually exist, and the canonical emotion/relation registries are checked. Product behavior is covered by Python unit, integration and CLI smoke tests.

A future Reaper runtime integration must first pass its own complete interpreter conformance suite, then execute tests/reaper_contracts.rpr directly. This release keeps the runtime boundary explicit rather than masking missing builtins with application-side mocks.
