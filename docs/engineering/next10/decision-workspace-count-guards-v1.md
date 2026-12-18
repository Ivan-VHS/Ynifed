# NEXT-10 — Decision workspace count integrity

**Task:** fail closed when a caller-supplied/public workspace struct contains counters beyond its fixed array capacities.

## Known / Inferred / Unknown

- **Known:** `yn_workspace` is a public concrete C struct with fixed arrays and independently writable count fields.
- **Known:** several functions iterate those counts or use them as array indexes before a common structural validity check.
- **Inferred:** a malformed or corrupted in-memory workspace can cause out-of-bounds reads/writes in query and mutation functions.
- **Unknown:** whether any current host passes corrupted structs; the public API must be robust independently of caller behavior.

## Rolling stages

| # | Deliverable | Dependency / reason | Acceptance evidence | Risk / contingency | Confidence | Status |
|---:|---|---|---|---|---|---|
| 1 | Inspect public workspace layout and all C API consumers | Establish fixed-array capacities and entry points | Header, implementation and test target inspected | None | High | Verified |
| 2 | Add one bounded count-invariant predicate | Avoid duplicated partial guards | Checks all five counters against their matching capacities | Do not inspect array contents in this predicate | High | Ready |
| 3 | Guard snapshot lookup and internal index traversal | Prevent out-of-range scans | Invalid snapshot_count produces no pointer | Preserve NULL query semantics | High | Predicted |
| 4 | Guard all workspace mutation APIs before count use | Prevent invalid count from reaching any loop/index | add/evolve/branch/relation/transition reject malformed state | Use existing YN_INVALID_RECORD result | High | Predicted |
| 5 | Retain defensive bounds in the low-level snapshot index helper | Protect future internal call sites | Helper rejects NULL/oversized counter | Avoid new public ABI | High | Predicted |
| 6 | Add per-counter malformed-state tests | Cover all five public counts | One negative fixture for each counter plus read lookup | Keep large workspace static to avoid stack pressure | High | Predicted |
| 7 | Assert rejection is non-mutating | Preserve failure atomicity | Revision and all count fields unchanged | None | High | Predicted |
| 8 | Build strict C11 decision target and run focused test | Verify compile and behavior | Existing native test workflow | Local clone unavailable; CI is authoritative | Medium | Predicted |
| 9 | Run sanitizer/static analysis workflow | Check memory access regressions | Sanitizer output | Runner availability | Medium | Predicted |
| 10 | Review ABI and diff | Release gate | Header unchanged; only private helper, C tests and task record | None | High | Predicted |

## Invariants

- No public struct layout, function signature or serialized format changes.
- Every public workspace API checks count integrity before iteration or indexing.
- Malformed workspaces fail closed; query returns NULL and mutators return `YN_INVALID_RECORD`.
- Rejected requests do not mutate workspace state.
- The archive remains an in-memory decision model; no remote repository writes or hardware access are introduced.
