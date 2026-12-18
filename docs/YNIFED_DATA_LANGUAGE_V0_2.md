# Ynifed Data Language v0.2

**Source extension:** \`.ynq\`  
**Native implementation:** C11 parser, typed schema model, contract verifier and bounded in-memory evaluator  
**Status:** executable alpha increment; not a durable database engine

## 1. Language identity

Ynifed is the database/storage language in this repository. The v0.2 profile extends the existing \`.ynq\` language rather than replacing the separate YNI (\`.yni\`), Ynifed-Core (\`.ynf\`) or Reaper (\`.rpr\`) surfaces.

The language uses a compact, distinctive vocabulary:

| Ynifed form | Database concept | v0.2 status |
|---|---|---|
| \`VAULT\` | database/catalogue | Executable declaration |
| \`WEAVE\` | entity/table | Executable declaration |
| \`FACET\` | typed field/column | Executable declaration |
| \`GRAIN\` | row/record | Executable in-memory record |
| \`VOW\` | invariant/check contract | Evaluated during record admission |
| \`SEAL\` | key/identity contract | Validated, including composite and foreign keys |
| \`BEACON\` | index declaration | Metadata validated; no physical index built |
| \`BOND\` | typed relationship | Endpoint and type compatibility validated |
| \`SEEK\` | query | Bounded filter, projection, sort, limit and aggregates |
| \`OATH\` | transaction contract | Isolation/ACID intent validated; no storage commit |
| \`ROLE\` | access role | Declarative policy metadata |
| \`GRANT\`, \`DENY\`, \`MASK\` | access declarations | Names/actions/facets validated; not enforced at runtime |

The existing \`DATABASE / ENTITY / FIELD / INVARIANT / RECORD / PROBE\` v0.1 syntax remains supported and is still covered by its original regression suite.

## 2. Example

~~~text
VAULT Commerce VERSION 2

WEAVE Customer
WEAVE Order

FACET Customer.id UUID ROOT
FACET Customer.email TEXT SOLO
FACET Customer.name TEXT REQUIRED
FACET Customer.age WHOLE REQUIRED
FACET Customer.balance MONEY UAH
FACET Customer.status ENUM CHOICES active blocked REQUIRED
FACET Customer.joined MOMENT

FACET Order.id UUID ROOT
FACET Order.customer_id UUID REQUIRED
FACET Order.total MONEY UAH
FACET Order.status ENUM CHOICES new paid cancelled REQUIRED

SEAL Customer.identity PRIMARY id
SEAL Customer.email_key UNIQUE email
SEAL Order.identity PRIMARY id
SEAL Order.customer FOREIGN customer_id -> Customer.id ON_DELETE DENY

BEACON Customer.email_index ON email UNIQUE BTREE
BOND Customer.orders ONE_TO_MANY Order VIA id -> customer_id ON_DELETE CASCADE

VOW Customer.adult age >= 18
VOW Customer.balance_nonnegative balance >= 0.00 UAH

GRAIN Customer id = "00000000-0000-4000-8000-000000000001" email = "ada@example.test" name = "Ada" age = 37 balance = 1250.50 UAH status = "active" joined = "2026-12-13T08:00:00Z"
GRAIN Order id = "10000000-0000-4000-8000-000000000001" customer_id = "00000000-0000-4000-8000-000000000001" total = 950.00 UAH status = "paid"

SEEK Customer WHERE age >= 21 ORDER BY name ASC LIMIT 20 PROJECT id name email EXPLAIN
SEEK Order AGGREGATE SUM total

OATH transfer ISOLATION SERIALIZABLE ACID TIMEOUT 5000 MS

ROLE analyst
GRANT analyst READ Customer id name
DENY analyst READ Customer email
MASK analyst Customer email
~~~

Run from the repository root:

~~~sh
make -C native test
native/build/ynifed-db validate database/examples/commerce.ynq
native/build/ynifed-db run database/examples/commerce.ynq
~~~

## 3. Implemented v0.2 surface

### Schema and identity

- \`VAULT\` identifies one source database and the v0.2 profile.
- \`WEAVE\` declares entities; the parser enforces entity and field capacities and rejects duplicate declarations.
- \`FACET\` declares typed fields. \`REQUIRED\` is the default; \`NULLABLE\`, \`SOLO\`, \`ROOT\`, \`SCALE n\` and \`CHOICES ...\` are supported modifiers.
- \`SEAL\` supports \`PRIMARY\`, \`FOREIGN\`, \`UNIQUE\`, \`COMPOSITE\`, \`SURROGATE\`, \`NATURAL\`, \`CANDIDATE\` and \`SUPER\` key classes. Key tuples are validated for uniqueness; primary fields must be present; foreign references must resolve to a unique target field with a matching type.
- \`BEACON\` validates one-to-four field index declarations and the \`BTREE\`, \`HASH\` or \`FULLTEXT\` method label. It is a schema declaration only; the current evaluator does not build or consult a physical index.
- \`BOND\` validates relation cardinality, endpoint names and endpoint type compatibility. Its delete action is declarative metadata and is not applied to stored rows.

### Value types

The current parser accepts the following type families:

| Ynifed type | Accepted aliases | Current validation |
|---|---|---|
| \`ID\` | — | Quoted bounded identifier |
| \`TEXT\` | \`STRING\` | Quoted bounded UTF-8 byte string |
| \`WHOLE\` | \`INT\`, \`INTEGER\` | Exact signed integer |
| \`FRACTION\` | \`DECIMAL\` | Fixed-scale exact decimal using \`SCALE 0..6\` |
| \`FLAG\` | \`BOOL\`, \`BOOLEAN\` | \`true\` or \`false\` |
| \`MONEY\` | — | Fixed-scale decimal plus explicit currency |
| \`QUANTITY\` | — | Exact integer plus explicit unit |
| \`DATE\` | \`DAY\` | \`YYYY-MM-DD\` shape |
| \`TIME\` | \`CLOCK\` | \`HH:MM\` or \`HH:MM:SS\` shape |
| \`MOMENT\` | \`TIMESTAMP\` | Timestamp shape with an explicit zone |
| \`INTERVAL\` | \`SPAN\` | Reserved textual duration representation |
| \`UUID\` | \`GUID\` | Canonical 36-character UUID form |
| \`JSON\` | — | Quoted object/array envelope; not a complete JSON parser |
| \`XML\` | — | Quoted element envelope; not a complete XML parser |
| \`BYTES\` | \`BINARY\` | Bounded quoted byte representation |
| \`ENUM\` | \`CHOICE\` | Quoted value from declared \`CHOICES\` |

Decimal and money values are represented as scaled signed integers. Money defaults to scale 2. Currency and quantity units must be explicit and match the field declaration; no implicit conversion, FX lookup or floating-point money arithmetic occurs.

The implementation currently does not accept array, set, nested-frame, arbitrary object, graph or large-payload values as executable field types. They remain language roadmap items.

### Invariants and rows

- Every non-nullable field must be present in a \`GRAIN\`.
- Repeated field assignments, unknown fields, duplicate identities and invalid values are rejected.
- \`VOW\` predicates are checked before a row is added to the in-memory program.
- Unique, primary, composite and foreign key constraints are checked after the complete input has been parsed.
- A failed parse or contract check fails closed; no query output is emitted.

### Query evaluator

\`SEEK\` currently supports:

- up to eight AND-connected \`WHERE\` predicates;
- comparison operators \`==\`, \`!=\`, \`>\`, \`>=\`, \`<\`, \`<=\`;
- a single \`ORDER BY field ASC|DESC\`;
- bounded \`LIMIT\` from 1 to 4096;
- a bounded \`PROJECT\` field list;
- scalar \`AGGREGATE COUNT|SUM|MEAN|MIN|MAX\` over supported numeric fields; \`SUM\`, \`MIN\` and \`MAX\` retain the field's fixed scale and unit, while \`MEAN\` is returned as an exact numerator/denominator with scale and unit to avoid silent rounding;
- \`EXPLAIN\` output containing source-line and schema provenance for returned records.

The current evaluator is a deterministic scan over in-memory records. It does not claim a cost-based optimizer, query AST/HIR/MIR/LIR pipeline, joins, set operations, grouping, window functions, cursors or incremental materialized views.

### Transaction and security declarations

\`OATH\` validates a named transaction contract, one of \`READ_COMMITTED\`, \`REPEATABLE_READ\`, \`SNAPSHOT\` or \`SERIALIZABLE\`, an ACID intent marker and a bounded timeout. The evaluator reports \`CONTRACT_VALIDATED\` and \`HOST_REQUIRED\`; it does not execute writes, commit, rollback, lock resources or promise durable ACID behavior.

\`ROLE\`, \`GRANT\`, \`DENY\` and \`MASK\` validate role names, actions and referenced schema fields. They are policy declarations only. Runtime authentication, authorization, field masking, audit enforcement and cryptographic key handling are not implemented by this increment.

## 4. Safety and resource bounds

The v0.2 parser retains the 256 KiB source cap, 2,047-byte physical-line cap, 127-byte token/string cap, 16 entities, 16 fields per entity, 256 records, 16 queries and eight predicates per query. Additional bounded capacities cover keys, indexes, relations, enum choices, roles and transaction contracts.

Parsing and validation happen before query execution. Unsupported syntax is rejected rather than guessed. The engine does not evaluate embedded code, perform network access, read credentials, open arbitrary files or execute mutation effects from \`.ynq\`.

## 5. Compatibility

The v0.1 \`DATABASE / ENTITY / FIELD / INVARIANT / RECORD / PROBE\` profile remains available through the same public C API and CLI. The public entrypoint selects the v0.2 profile when the source begins with \`VAULT\`; otherwise it uses the v0.1 parser.

## 6. Vocabulary coverage and staged implementation

The language design reserves coherent names for the larger Ynifed vocabulary:

| Family | Ynifed vocabulary | v0.2 status |
|---|---|---|
| Core data model | vault, weave, grain, facet, vow, seal, beacon, bond | Partly executable as described above |
| Query model | seek, show/project, filter, order, limit, aggregate | Bounded subset executable |
| Graph | network, point, link, trail, walk, recur | Specified; no graph store/traversal runtime |
| Transactions | oath, isolate, hold, mutex, latch, checkpoint, rewind, commit | OATH contract validation only |
| Recovery | ledger, write-ahead log, freeze, restore, backup, still | Specified; no v0.2 WAL/recovery engine |
| Distribution | origin, follower, constellation, slice, zone, route, replicate | Specified; no replication transport or distributed commit |
| Runtime resources | near/cache, staging/buffer, dock/connection pool, cursor | Specified; not implemented |
| Views and routines | lens, stored/live/frozen, function, routine, react | Specified; not implemented in .ynq |
| Security | role, grant, deny, mask, tokenize, blur, alias, audit | Role metadata subset validated; no runtime enforcement |
| Network | TLS, VPN, firewall, proxy, gateway, broker | Specified; no network client/server capability |
| Events | queue, stream, event, listen, emit, notify, alert | Specified; no event broker or delivery engine |
| Observability | watch, measure, trace, profile, bench, latency, throughput | Specified; no live telemetry backend |
| Optimizer | plan, stats, histogram, selectivity, cardinality, cost, rewrite | Query scan only; no cost-based optimizer |
| Data pipelines | flow, extract, capture, transform, load, deliver | Specified; no ETL runtime |
| Analytics | warehouse, lake, showcase, cube, dimension, fact, star, snowflake, galaxy | Specified; no analytics engine |
| Semantics | ontology, taxonomy, lexicon, thesaurus, synonym, relation | Specified; no semantic engine |
| Object model | compose, aggregate, extends, poly, abstract, interface, contract | Specified; no object runtime |
| Metadata/tooling | manifest, descriptor, annotation, config, migration, version | Transaction and access metadata subset only |
| Lexical and locale | Unicode, UTF-8, ASCII, Latin-1, CP1251, collation, locale, timezone, DST, epoch | Source is byte-bounded; full collation/locale/timezone engine not implemented |
| Numeric/time extensions | decimal precision, scale, float, money, currency, year-month and day-second intervals | Fixed-scale decimal/money subset; float and full interval arithmetic not implemented |

Names from the design such as \`isolate\`, \`commit\`, \`rewind\`, \`checkpoint\`, \`ledger\`, \`replicate\`, \`constellation\`, \`slice\`, \`zone\`, \`lens\`, \`watch\`, \`flow\`, \`warehouse\` and \`ontology\` are vocabulary reservations, not evidence of runtime features.

## 7. Remaining architecture stages

1. Canonical typed expression AST and separation of logical/physical plans.
2. Relational joins, set operations, grouping and bounded cursor semantics.
3. Graph declarations, referential traversal and cycle/resource budgets.
4. A durable storage adapter with explicit host capabilities, WAL, snapshots and crash-recovery tests.
5. Transaction execution with isolation, locking, deadlock handling and atomic commit evidence.
6. A physical index implementation and measured statistics.
7. Event log, subscriptions, deterministic replay and incremental query deltas.
8. Replication, sharding, backup transport and recovery verification.
9. Runtime authorization, auditing, cryptographic key/transport integration and policy tests.
10. ETL, warehouse/cube, semantic and observability subsystems.

Until those stages have working source and regression evidence, Ynifed v0.2 remains a bounded C11 language alpha with deterministic in-memory execution, not a production DBMS.
