# NEXT-10 — Ynifed decision workspace view v1

## Known / Inferred / Unknown

**Known**
- Ynifed owns a durable decision archive, alternatives, snapshots, graph relations, lifecycle, timeline, audit and read-only impact traces. Its Reaper source contracts are static/source-level unless a pinned Reaper runtime is explicitly run.

**Boundary**
- The view does not merge peer repositories, fetch networks, execute peer source or write into GitHub. Export remains local and governed by existing archive policy.

**Unknown**
- The native toolkit and exact renderer path exercised in every supported deployment.
- Whether platform accessibility APIs and full input routing are available on all targets.
- No pixel-level or end-to-end host integration is claimed by a semantic Reaper view model.

## Ten-stage rolling forecast

| # | Stage / outcome | Reason and dependency | Acceptance evidence | Risk / contingency | Confidence | Status |
|---|---|---|---|---|---|---|
| 1 | Inspect decision archive and YNI boundaries | Confirm ownership and static Reaper evidence status | Current core/CLI/security module inventory | Do not claim runtime execution from source presence | High | Verified |
| 2 | Add decision workspace semantic tree | Expose capture, timeline, graph, audit and export views | Eleven nodes and eight navigation entries | Keep archive schema unchanged | High | Implemented |
| 3 | Check navigation and command boundaries | Ensure local view cannot add peer effects | Source checks for forbidden network/write commands | Runtime proof is not implied | High | Written; source-level |
| 4 | Bind capture and snapshot views | Reuse existing capture and snapshot APIs | Stable IDs and temporal invariant fixtures | No duplicate archive format | Medium | Predicted |
| 5 | Bind graph and timeline views | Preserve directed relation and time constraints | Cycle and temporal regression tests | Impact path remains read-only | High | Predicted |
| 6 | Expose lifecycle and alternative inspector | Keep terminal and reopen transitions explicit | Lifecycle transition and branch tests | Do not rewrite decision snapshots | High | Predicted |
| 7 | Connect audit and provenance panel | Present integrity evidence without editing it | Hash/signature and source-link checks | No unaudited mutable view state | High | Predicted |
| 8 | Add keyboard/accessibility contract | Make archive navigation usable without pointer | Focus order and accessible-name tests | Host implementation unknown | Medium | Predicted |
| 9 | Run source-level contract and archive tests | Keep evidence classes separate | Reaper static check, YNI native tests and adapter tests | Only report the checks actually run | Medium | Predicted |
| 10 | Document native host boundary | Separate view contract from shipped UI integration | Versioned interface and test evidence | No desktop renderer claim without host proof | High | Predicted |

## Current milestone

The local semantic view source and regression fixtures have been added to the task branch. A Reaper executable was not present in the current execution environment, so runtime checks are still pending; no test pass is claimed here. Native rendering and host event dispatch remain later integration stages.
