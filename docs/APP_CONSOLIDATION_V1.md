# Ynifed — application consolidation standard v1

**Status:** repository-specific integration contract and implementation gate. This file records the current application shape and defines how existing working parts become one coherent product without inventing backend parity.

## Product boundary

Ynifed is the durable decision and federation workbench. It combines decision snapshots, YNI relationship manifests, the .ynq data-language alpha, Reaper-owned Nexus plans and the bounded Ynifed-Core proof prototype without pretending they share one runtime.

Consolidation means one user journey, shared contracts and clear module ownership. It does not mean merging unrelated repositories, rewriting working subsystems, or creating a generic `utils` layer.

## Unified application model

- **Decision Archive:** Owns decisions, alternatives, context, lifecycle, references, revisions and durable local audit history.
- **YNI federation manifests:** C11 parser/validator owns repository identities, directed links, typed contracts and bounded read-only topology traces.
- **Ynifed Data Language:** The .ynq alpha owns bounded schema/record declarations and in-memory probes; it is not a durable database engine.
- **Nexus query/application layer:** Reaper `.rpr` owns application-level contracts and query plans; it is not a YNI parser or .ynq engine.
- **Ynifed-Core:** The supported .ynf subset and proof engine report PROVEN / REFUTED / UNKNOWN with explicit solver limits.
- **Workbench:** A single local-first desktop shell routes to owner-specific adapters and displays provenance and status.

## Canonical user workflows

1. Capture a decision with project, context, alternatives, sources and explicit lifecycle.
2. Inspect its timeline, revision history and audit-chain integrity.
3. Validate a YNI manifest and generate a bounded read-only reachability/impact trace.
4. Run .ynq validation/probes or .ynf proof checks only through their own declared engines.
5. Display all outputs in one workbench while preserving distinct artifact types, engines and evidence grades.

## Shared contracts

- Never merge YNI, .ynq, .ynf and Reaper `.rpr` grammars or execution models.
- Stable IDs, versioned schemas, source hashes and lifecycle fields are mandatory for durable records.
- A federation edge is executable dependency only when maturity, version and consumer evidence establish it; planned/specification-only links remain non-runtime.
- Proof outcomes preserve PROVEN, REFUTED and UNKNOWN; missing solver or timeout is not success.
- Decision audit hash chains link integrity but are not digital signatures.

## Entry points

- `ynifed` — decision archive CLI.
- `ynifedc prove FILE.ynf --target-bits 64 --timeout-ms 5000 --json` — proof prototype.
- `make -C native test` — YNI and .ynq native tests.
- `native/build/ynifed-native validate FILE.yni` / `trace ...` — YNI tools.
- `native/build/ynifed-db validate|run FILE.ynq` — bounded .ynq alpha.
- Ynifed Nexus contracts execute through the pinned Reaper reference runtime.

## State and lifecycle

Local decision storage and revision history are authoritative for the archive. YNI manifests and proof artifacts are immutable inputs for a given validation run. Query execution is bounded and in-memory where stated. Remote synchronization, Git operations and network access are not implicit.

## Error and diagnostic contract

Every surface keeps its own diagnostic namespace and typed error categories, with one workbench envelope for display: component, code, severity, source location, artifact ID, evidence state and remediation. An engine error must not be converted to a passing result.

## Security and side-effect boundary

YNI traces only declared local manifest topology; it does not access GitHub, credentials, repository source or remote APIs. Decision archive remains local-first. .ynq and .ynf are bounded inputs, not arbitrary code. Preserve all source and provenance.

## Verification baseline

- `ynifed capture ...` / `timeline` / `audit verify` archive workflow tests.
- `make -C native test`
- Validate and trace the checked-in `.yni` example.
- Validate and run `.ynq` fixtures and malformed/bounds cases.
- Run `.ynf` proof fixtures for PROVEN / REFUTED / UNKNOWN, including timeout and missing solver.

## Explicit non-goals and unqualified capabilities

- One universal execution runtime for all Ynifed languages.
- Remote GitHub/repository mutation from YNI.
- A production durable database/WAL/MVCC engine for .ynq.
- A formal proof certificate claim beyond the current proof report.

## Implementation sequence

1. Define a workbench operation catalogue with one adapter owner per artifact family.
2. Unify request/result and diagnostic display envelopes while retaining each engine's native schema and status.
3. Connect the desktop to archive, YNI, .ynq and .ynf through explicit versioned local adapters.
4. Add end-to-end tests that prove source artifact → engine → result → provenance round-trips.
5. Keep Reaper Nexus contracts separately pinned and test their compatibility without moving ownership.

## Acceptance gate

The application is consolidated only when every advertised operation has one owner, one versioned request/result contract, deterministic error behavior, an explicit state/side-effect policy, tests at module and end-to-end workflow boundaries, and documentation tied to actual supported entry points. A manifest or architecture document alone is not evidence that a runtime feature has been implemented.
