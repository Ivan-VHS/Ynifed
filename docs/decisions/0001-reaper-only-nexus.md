# ADR 0001 — Reaper-only implementation for the Ynifed Nexus application

**Date:** 2026-12-13  
**Status:** accepted for new Nexus application logic  
**Decision owners:** Ynifed maintainers

## Context

The product request explicitly requires Reaper instead of other implementation languages for Ynifed. The repository predates this decision and contains a Python SQLite/archive compatibility package, a C11 YNI frontend, and Reaper source-level contracts. Existing repository policy distinguishes source-level Reaper checks from actual runtime execution.

Current Reaper provides a usable reference runtime for its documented language slice, including bounded JSON read/write, path inspection, collection operations and maps. The currently inspected language profile does not expose a general HTTP/TCP client or a directory enumeration API. The runtime also has no Reaper-native SQLite/WAL service in this repository.

## Decision

1. All new Ynifed Nexus domain behavior, validation, contract rules, query-plan semantics and application policy are authored in Reaper `.rpr`.
2. Do not introduce new Python, Rust, Go, C/C++, TypeScript or other-language product logic for this feature.
3. Keep existing Python archive/SQLite and C11 YNI components intact as legacy compatibility surfaces. Do not delete, rewrite or claim they have been ported.
4. Reaper owns the domain predicates and data contracts. Host I/O must be explicit, capability-gated and supplied through a verified Reaper host interface.
5. Begin with a normalized, revision-pinned, read-only manifest boundary. This makes the catalogue model testable before a filesystem walker or remote host connector exists.
6. IDs are derived from source identity, relative path and unit type. Dependency graphs reject dangling edges, self-edges, cycles and work-budget exhaustion.
7. Consumer contracts express required fields, operations and events. Any required surface removed from a provider is a breaking change for that consumer.
8. NQL v1 starts as a validated deterministic plan representation. A textual grammar, type checker, optimizer and SQL translator are separate stages and must not be implied by a plan evaluator.
9. No new database, HTTP, GitHub API, PostgreSQL protocol or IDE feature is claimed until the required Reaper host capabilities and end-to-end tests exist.

## Consequences

This keeps the new product logic in the requested language and avoids a parallel second implementation. It also means the first increment is deliberately narrower than the requested full platform: there is no live local/GitHub crawler, new durable Reaper database, remote contract extraction, SQL wire adapter or Covenant Studio. Existing SQLite behavior remains available only through its historical adapter and is not a Reaper-only migration.

Reaper must gain tested, bounded directory enumeration, HTTP/TLS, secret-handle access and a storage transaction interface before those capabilities can be implemented honestly without another language. The host must supply capabilities; Reaper source cannot grant itself privileges.

## Verification rule

A Reaper module is called runtime-tested only when the pinned Reaper reference interpreter and bytecode VM both execute its regression fixture successfully. Source inventory, import checks and static contract inspection are weaker evidence and must be labelled accordingly.
