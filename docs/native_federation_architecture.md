# Ynifed native federation architecture

**Profile:** YNI native preview 0.3.0
**Primary workstream:** Domain & Integration Engineering
**Native implementation language:** C11
**Source format:** YNI v1 (`.yni`)

## Purpose

Ynifed gains a native, declarative inter-repository contract surface for repository identity, directed links, interface maturity, bounded impact traces and durable decision provenance. It does not become a universal runtime or absorb repository-owned implementations.

## Layers

1. **YNI source** — UTF-8 `.yni` declarations for repository identity, directed links, interfaces, contracts, effects, maturity and impact traces.
2. **C11 native front end** — bounded lexer/parser, typed in-memory document, semantic validator and BFS path tracer.
3. **Contract gate** — validates endpoint ownership, unique directed edges, complete matrix declarations, transport/maturity consistency, explicit contracts and the allowlisted effect model.
4. **Existing archive bridge** — the pre-existing decision snapshot, lifecycle, temporal graph, SQLite/WAL, EVSP and audit subsystems remain compatibility-owned. This phase does not rewrite their persistence or IDs.
5. **CI/conformance** — native C11 compilation with warnings-as-errors, positive/negative boundary tests and execution against the canonical six-repository fixture.

## Federation authority

The sample manifest is a checked projection of `Reaper/federation/ivan-vhs-six-repo.v1.rpr`. The matrix contains six repositories and 30 ordered non-self pairs. Each of the 15 non-empty edges has an explicit contract record; intentional absences are represented as `none / not-applicable.v1 / not_applicable`, not omitted. Maturity values are retained exactly rather than promoted to implemented status.

Reaper remains the federation policy/language authority. Ynifed is the durable registry and impact-analysis tool. Producers remain authoritative for their interfaces and evidence; Ynifed's manifest does not turn a planned edge into an installed dependency.

## Security and failure behavior

- Remote URLs are metadata only; the native parser never opens them.
- No implicit library loading, Git mutation, credential access, device access, filesystem writes or network requests exist in YNI v1.
- `penetration` is a read-only graph route. It is not security exploitation or an access attempt.
- Unknown declarations, invalid IDs, unsupported effects/transports, duplicate edges, missing endpoints, unsupported maturity, over-budget limits and unreachable traces fail closed.
- Source input is capped at 8 MiB; bundle metadata is capped at 500 MiB; fixed array capacities and graph depth are checked before use.
- The parser never publishes a partially validated document as a successful result.

## Status

Implemented in this slice: C11 front end, YNI v1 grammar, canonical six-repository fixture, six-node/30-link validation, 15 explicit link contracts, three read-only impact traces, C11 test target and CI invocation.

Not implemented: binary YNFB packer, chunked/streaming archive I/O, 500 MiB payload round-trip, live GitHub synchronization, remote contract execution, cryptographic signing of YNI bundles, migration of the existing Python storage adapter, or semantic proof of peer behavior.
