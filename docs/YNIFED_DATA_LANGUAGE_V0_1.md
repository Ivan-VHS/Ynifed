# Ynifed Data Language (YDL) v0.1

**Source extension:** .ynq  
**Native implementation:** C11 lexer, bounded parser, typed query-plan IR and in-memory executor  
**Profile:** executable alpha slice; not a production storage engine

## 1. Language identity

The database language is named **Ynifed**. Its source files use .ynq so that they remain distinct from:

- .yni — YNI inter-repository topology and contract manifests;
- .ynf — the existing Ynifed-Core proof/compiler source profile;
- .rpr — Reaper-owned language and policy artifacts.

Ynifed Data Language is a bounded domain-specific language for typed entities, invariant-governed records and predicate queries. It is not a general-purpose replacement for Reaper and does not change ownership of YNI federation manifests.

## 2. First executable profile

The C11 implementation currently supports:

- DATABASE and ENTITY declarations;
- ID, TEXT, INT, BOOL, MONEY and QUANTITY fields;
- explicit currency/unit declarations for MONEY and QUANTITY;
- exact signed integer values, plus exact two-decimal MONEY values stored as minor units;
- named invariants with typed comparison predicates;
- complete RECORD declarations with required fields and unique IDs;
- PROBE queries with up to eight AND-connected predicates;
- compile-time field/type/operator/unit validation;
- fail-closed record validation with structured violated_invariant diagnostics;
- EXPLAIN output binding result rows to input record line, schema name/version, predicates and validated invariants;
- bounded, deterministic, in-memory execution.

## 3. Example

~~~text
DATABASE Ynifed VERSION 0.1

ENTITY Account
FIELD Account.id ID
FIELD Account.owner TEXT
FIELD Account.balance MONEY USD
INVARIANT Account.nonnegative_balance balance >= 0.00 USD

RECORD Account id = "acct-1" owner = "core" balance = 1250.50 USD

PROBE Account FILTER_PREDICATE balance >= 100.00 USD AND owner == "core" EXPLAIN
~~~

Run the example from the repository root:

~~~sh
make -C native test
native/build/ynifed-db validate database/examples/portfolio.ynq
native/build/ynifed-db run database/examples/portfolio.ynq
~~~

## 4. Semantics and safety

A field has one declared type. ID/TEXT predicates accept quoted strings and only equality/inequality operators. BOOL predicates accept true/false and equality/inequality. INT and QUANTITY use exact integers. MONEY accepts at most two fractional decimal places and stores cents in a signed 64-bit integer. MONEY and QUANTITY comparisons require the literal's currency/unit to equal the field declaration; no implicit conversion or FX lookup exists in v0.1.

Every RECORD must provide every declared field exactly once. A record is accepted only after all entity invariants pass. A repeated ID within the same entity is rejected. A failed invariant returns a structured contract diagnostic and no query result is emitted.

PROBE compiles its fields, operators, literal types and units before scanning records. EXPLAIN reports the source RECORD line, schema identity/version, the predicates satisfied by the row and the invariants validated on insertion. Provenance is limited to the loaded source program; no persistent lineage catalog is claimed.

## 5. Resource bounds

The source is limited to 256 KiB, a physical line to 2,047 bytes, a token/string to 127 bytes, 16 entities, 16 fields and 16 invariants per entity, 256 records, 16 queries and eight predicates per query. The implementation uses bounded arrays and rejects excess input.

## 6. Deliberate non-claims

This alpha does not yet provide durable database files, WAL, MVCC, distributed transactions, concurrent writers, a graph storage engine, incremental subscriptions, branchable snapshots, hypothetical-world overlays, query-cost guarantees, privacy budgets/differential privacy, migration rollback proofs, interpolation, native code generation or an independently checkable proof certificate. It does not guarantee query latency or memory use beyond its declared input/capacity bounds.

The next architecture stages are: canonical typed expression AST and HIR/MIR/LIR separation; provenance DAGs across derived values; immutable snapshot/event log with deterministic replay; transactional persistent storage; query dependency graphs and incremental deltas; scenario overlays; resource-cost model; privacy/effect checking; schema-consumer compatibility and migration verification.

 
## Candidate and composite keys (alpha extension)

The storage profile accepts named key declarations before the first record:

~~~text
PRIMARY_KEY Account.owner_region owner region
UNIQUE Account.email_address email
~~~

A PRIMARY_KEY declares the entity's one composite primary key. UNIQUE declares an additional candidate-key constraint. Each declaration names one or more fields; repeated fields or duplicate constraint names are rejected. An entity may declare at most one primary key and up to 16 total named key constraints.

Every complete record is checked against prior records of the same entity. A primary-key or unique-key collision rejects the entire source program with a contract diagnostic whose violated_invariant identifies the named constraint. Values are compared using their already validated field types; MONEY comparisons use exact minor units and QUANTITY comparisons remain scoped to the declared unit.

This is source-loaded validation over the bounded in-memory alpha, not a disk-backed index or concurrent uniqueness guarantee. The existing implicit uniqueness check for a field named id remains compatible.
