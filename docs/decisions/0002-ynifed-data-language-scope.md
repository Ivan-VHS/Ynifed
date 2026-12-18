# ADR 0002 — Ynifed Data Language as a database-only DSL

**Date:** 2026-12-13  
**Status:** accepted, scoped implementation  
**Decision owners:** Ynifed maintainers

## Context

The repository's accepted ADR 0001 assigns new Ynifed Nexus application/domain/contract/query behavior to Reaper .rpr. Reaper owns catalogue policy, provider/consumer contracts, workflows and NQL plan semantics. This request separately authorizes a dedicated database language named Ynifed Data Language, with its own .ynq source profile.

## Decision

1. .ynq is a bounded database/storage-language surface for typed stored values, explicit units/currencies, complete records, local invariants, primitive record predicates and result explanation.
2. The first implementation may have a native C11 lexer/parser and deterministic in-memory evaluator as a bounded database-language runtime slice. C is its implementation anchor, not a new application-policy language.
3. Reaper remains the canonical language for Ynifed Nexus catalogue behavior, business rules, provider/consumer compatibility, workflows, application orchestration and NQL query plans.
4. .ynq is not Reaper NQL, not a second implementation of NQL plans, not a general-purpose peer language and not a replacement for YNI .yni, Ynifed-Core .ynf or Reaper .rpr.
5. The alpha source document contains its finite records. No durable storage API, Chronicle backend, WAL, MVCC, crash recovery, distributed transactions or storage host capability is implied.
6. A future integration with Reaper must use an explicit, versioned storage contract. It must not move application predicates or NQL semantics into .ynq.

## Implemented profile

The v0.1 alpha supports:

- DATABASE, ENTITY and FIELD declarations;
- ID, TEXT, INT, BOOL, MONEY and QUANTITY fields;
- explicit currency/unit labels and exact fixed two-decimal money literals;
- named single-predicate invariants checked when records are loaded;
- complete record validation and unique per-entity IDs;
- bounded PROBE predicates and optional EXPLAIN;
- fail-closed type, invariant, syntax and resource diagnostics.

The executor scans only the bounded in-memory records supplied in the .ynq source. EXPLAIN identifies the source record line, schema identity/version, query predicates and invariants checked on ingestion. It is a source-level provenance explanation, not a durable provenance DAG or an independently checkable proof.

## Explicit non-claims

The v0.1 implementation is not a production database. It does not yet provide:

- persistent pages/files, WAL, MVCC, locking or concurrent transactions;
- an independently stored event log, branchable temporal snapshots or deterministic replay;
- incremental change subscriptions or distributed query execution;
- hypothetical worlds/scenario overlays;
- guaranteed latency/read/compute cost budgets;
- privacy policies, masking or differential privacy;
- schema-consumer compatibility checking or migration rollback proofs;
- graph-native persistence, an SQL parser, PostgreSQL wire protocol or ORM compatibility;
- a bridge to Reaper NQL or Chronicle storage.

These are future, separately gated design and implementation stages. Passing the current parser tests does not establish their availability or production readiness.

## Verification

The source language, native API and supported capacity bounds are documented in Ynifed Data Language v0.1. The executable regression suite is native/ynifed_db/tests/test_ynifed_db.c; the complete native suite is make -C native test.

 
## Composite and candidate keys

The database-only profile now supports one named PRIMARY_KEY per entity and additional named UNIQUE constraints, each over one or more fields. These constraints are checked while source records are loaded into the bounded in-memory program. They do not imply a durable index, concurrency control or persistent uniqueness guarantee.
