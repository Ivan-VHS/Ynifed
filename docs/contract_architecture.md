# Contract-first architecture

## Purpose

Ynifed remains a decision-context archive. The contract-first model makes its decision records, alternatives, relations, lifecycle transitions, source bindings and exports subject to explicit, reviewable rules. It does not turn Ynifed into a general-purpose programming language or move SQLite, filesystem or Git I/O out of the Python host adapter.

A **Pact** is the named agreement at a boundary. It groups the caller's preconditions, the state invariants that must hold, the effects the operation is allowed to use, resource bounds and the expected state transition. In the current Reaper grammar, Pacts are expressed as exported `craft` functions in `src/core/pacts.rpr`; no new `pact { ... }` grammar is assumed.

## Contract layers

| Layer | Responsibility | Verification status |
|---|---|---|
| Reaper source contracts | Canonical domain vocabulary, preconditions, graph/lifecycle rules, revision steps, archive bounds and effect declarations | Source-level static checks; Reaper parsing/execution is not claimed |
| Python domain boundary | Reject malformed records, invalid nested values, non-integral timestamps/versions and broken snapshot invariants | Executed by unit and integration tests |
| SQLite transaction boundary | Enforce schema constraints, foreign keys, WAL durability and all-or-nothing mutations | Executed by storage tests |
| Archive boundary | Validate EVSP magic/version, exact payload size, configured bounds, CRC, JSON shape and reconstructed Snapshot invariants | Executed by archive tests |
| CI | Check Reaper source inventory/imports/exports and run host-adapter regression tests | Executed by `scripts/build.sh` and CI |

The source contract is the normative vocabulary and policy description. The Python adapter is the current executable enforcement point because the repository's pinned Reaper parser/runtime cannot yet parse and execute the application sources. Tests deliberately distinguish these two facts.

## Pacts and guarantees

### Snapshot pact

A snapshot requires non-empty content, author and project context. Its creation timestamp is a non-negative integer; its modification timestamp cannot precede creation; its version is a positive integer. Nested branch and relation records must have the correct domain types. Metadata is a string-to-string map, and a present lifecycle status must belong to the canonical lifecycle vocabulary.

A branch requires a non-empty identifier, alternative content and rejection reason. Its timestamp must be an integer within the containing snapshot's recorded lifetime. A relation requires a non-empty target identifier, a known relation kind and a textual context note.

### Revision pact

A committed content revision advances the version by exactly one and advances the modification timestamp monotonically. The storage adapter checks an optional expected version before writing and uses a single SQLite transaction for the snapshot update and revision row. A stale expected version raises a conflict rather than overwriting a newer revision.

### Lifecycle pact

Only the declared transitions are valid:

- `proposed → active | abandoned`
- `active → accepted | abandoned | superseded`
- `accepted → superseded`
- `abandoned → active | superseded`
- `superseded` is terminal.

The current state and the transition event are updated in the same storage transaction. A rejected transition must leave both unchanged.

### Relation pact

The canonical relation vocabulary remains `extends`, `depends_on`, `contradicts`, `inspired_by`, `replaces` and `parallel`. `extends` and `depends_on` require the target to be no newer than the source and must not introduce a cycle. Self-edges and missing endpoints are rejected.

### Archive and resource pact

EVSP v1 uses the `EVSP` magic, format version 1, exact payload-length matching, CRC32 and a 256 MiB maximum for each variable-sized payload component. CRC32 is corruption detection, not authenticity. The decoder validates the complete archive before returning a Snapshot; it does not publish partial restored state.

Resource-budget contracts are explicit bounds checks, not a real-time scheduler or a claim that every operation has a statically proven execution cost.

### Effect pact

The catalog names the host effects used by this application: SQLite read/write, filesystem read/write, read-only Git inspection and GPG signing/verification. Git inventory remains read-only. The allowlist documents the intended capability boundary; it is not yet a language-enforced sandbox for arbitrary Python or third-party library code. No network capability is granted by the Ynifed contract catalog.

## Failure ownership

- Invalid caller input is rejected at the application boundary before a write begins.
- Missing referenced snapshots, illegal transitions and optimistic-version conflicts are reported as domain errors.
- A failed operation inside a storage transaction rolls the transaction back.
- Invalid or corrupted EVSP data is rejected before a Snapshot is returned.
- A broken audit hash chain is reported by audit verification; SHA-256 hashes, optional GPG signatures and external trusted timestamps remain distinct concepts.

## Verification policy

Positive, negative and boundary cases are covered in both the Reaper source fixture and Python host-adapter tests. Python tests verify actual application behavior. Reaper source tests verify file presence, import resolution and exported vocabulary; they do not simulate or replace the missing Reaper parser/runtime.

The next compatibility gate is real parser/runtime execution against the pinned Reaper revision. Until that gate passes, documentation, release notes and CI must call these **source-level Reaper contracts** and must not describe them as machine-checked proofs or an executed native Reaper backend.

No SQLite schema or EVSP format migration is introduced by this contract consolidation.
