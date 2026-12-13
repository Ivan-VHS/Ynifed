# Ynifed Nexus — Stage 1 implementation report

**Report date:** 2026-12-13  
**Branch:** `feat/reaper-nexus-catalog-stage1`  
**Stage status:** partial foundation; Stage 1 is not complete

## Implemented in Reaper

- Stable catalogue identity from source ID, relative path and unit type.
- Bounded entity and manifest validation, including metadata arrays, lifecycle, maturity, criticality, licence, build/test/documentation fields and environment-variable names only.
- Duplicate identity, dangling dependency, self-edge, graph-cycle, path traversal, depth and work-budget rejection.
- Deterministic catalogue ordering by criticality, maturity, update time, domain, name and ID.
- Read-only normalized JSON manifest intake; source paths are not written.
- Provider/consumer contract validation with required fields, operations and events.
- Affected-consumer detection and conservative compatibility classification.
- NQL plan validation/evaluation for filter, dependency edge, historical timestamp bound, order and limit operations.
- Runnable Reaper CLI catalogue preview over the checked-in JSON manifest.
- Positive and negative Reaper contract fixture plus a pinned-runtime CI workflow exercising both tree-walk and VM engines.

## Not implemented

- Filesystem directory enumeration or recursive local scan.
- Remote GitHub/GitLab/Bitbucket API client, token handle management or repository traversal.
- Manifest extraction from arbitrary package/build/container/API formats.
- Durable Reaper-native database, WAL, MVCC, crash recovery, temporal indexes or transaction API.
- Persistent event bus or append-only audit store.
- Contract signature verification, OpenAPI/AsyncAPI/protobuf/GraphQL extraction or CI merge blocking.
- NQL textual parser, static type checker, optimizer or SQL translator.
- PostgreSQL wire protocol or existing-driver compatibility.
- Covenant Studio web/desktop application, NQL LSP, query debugger or migration designer.

The legacy Python SQLite/WAL archive and C11 YNI frontend remain unchanged compatibility components. Their presence is not evidence that the newly requested Reaper-only Nexus implementation has those capabilities.

## Architecture assumptions

- The first catalogue input is an explicit normalized manifest with a pinned source revision.
- Source content remains read-only.
- A catalogue ID identifies one unit boundary at one source identity/path/type; revisions update the same logical identity.
- Environment metadata contains names only, never values.
- Query and graph work is bounded; limit exhaustion rejects the request.
- Reaper's host runtime must add and test directory, HTTP/TLS, secret-handle and storage transaction capabilities before the next stage can implement automatic discovery and persistence.

## Verification

The workflow `.github/workflows/reaper-nexus-conformance.yml` checks out the pinned Reaper compiler/runtime, checks every new `.rpr` module, and executes `tests/reaper_nexus_contracts.rpr` through both the tree-walk reference engine and bytecode VM. This report intentionally does not mark runtime verification green until GitHub Actions reports success for the branch.

## Next increment

Add a capability-backed Reaper host interface for bounded directory enumeration and repository transport, then implement repeatable local/GitHub source enumeration and evidence extraction. Preserve the manifest model as the test boundary. Add a durable persistence contract only after the Reaper host can prove atomic writes, recovery and snapshot semantics.
