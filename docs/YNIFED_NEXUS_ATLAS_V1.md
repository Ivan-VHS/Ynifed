# Ynifed Atlas — Reaper query workspace v1

**Status:** executable semantic slice; not a production database engine  
**Implementation language:** Reaper .rpr  
**Input boundary:** explicit, read-only, revision-pinned normalized JSON store

## Delivered in this increment

- **Specification-first store contract:** versioned top-level schema, stable table and column declarations, nullability, primary-key uniqueness, foreign-key target typing and row-reference integrity, typed values and bounded row/table/column counts.
- **Schema catalog:** deterministic enumeration of table names, column descriptors, declared primary keys, declared foreign keys, descriptive index metadata and row counts. Index declarations are descriptive metadata; this version does not build physical indexes.
- **Typed query plans:** validated plan objects support equality/inequality/range/text/list/null predicates, one bounded inner/left equijoin, dotted nested-field access, deterministic ordering, grouping with count/sum/avg/min/max, projection and limits. Plans have a fixed schema and operation budget.
- **Relational and document views:** records remain maps; map/list columns retain nested JSON values. Point lookup returns a document without flattening nested data.
- **Graph view:** bounded breadth-first traversal over the relations table. Unknown relation kinds, missing roots, dangling endpoints, depth/node exhaustion and malformed data fail closed.
- **Temporal view:** as-of lookup selects the latest retained row for a key whose timestamp does not exceed the requested point in time.
- **Integrity report:** validates the normalized store and reports table/row counts and source revision.

The app in apps/nexus/atlas.rpr loads the checked-in seed and runs a repeatable catalogue/query/graph preview. The Reaper conformance fixture exercises positive and negative contracts. The pinned workflow checks and executes both fixture and app through the reference interpreter and bytecode VM.

## Query plan shape

Atlas consumes a validated Reaper map, not SQL text:

~~~reaper
make plan := {
    "schema": atlas["ATLAS_QUERY_SCHEMA"],
    "source": "snapshots",
    "steps": [
        {"op": "filter", "field": "project_context", "operator": "eq", "value": "Atlas"},
        {"op": "order", "field": "timestamp_created", "direction": "asc"},
        {"op": "limit", "count": 100}
    ],
    "select": ["snapshot_id", "content", "project_context"]
}
make result := atlas["atlas_query_execute"](store, plan)
~~~

The evaluator returns a column list plus positional row arrays. Keeping the plan as explicit data makes validation deterministic and leaves a later textual NQL parser as a separate language stage.

## Safety and resource policy

- Store schema, source revision, table count, column count, row count and primary-key uniqueness are validated before query evaluation.
- Names are checked as identifiers; unknown columns, types and operations are rejected.
- Values are checked against declared scalar/container types; numeric inputs must be finite.
- Query plans are limited to 16 operations, 32 projected fields and at most 512 rows per table/result.
- Join expansion has a hard row ceiling. Graph traversal has explicit depth/node ceilings and fails closed on exhaustion.
- The source JSON is read-only. The app does not rewrite its input or inspect environment variables/credentials. Any future credential inventory may store names only, never values.

## Explicitly not implemented

Atlas v1 is not yet a durable database. The pinned Reaper host provides bounded JSON read/write and path inspection, but this Atlas application deliberately uses read-only input. There is no Reaper-native transaction service, WAL, MVCC, crash recovery, persistent event log, temporal index, physical index builder or database branch/merge implementation.

Also unimplemented: textual NQL/SQL parsers, static query type checker, optimizer, SQL translation, PostgreSQL wire protocol, existing-driver compatibility, network/database server, horizontal replication, automatic schema migrations, cross-repository dependency pull-request generation, at-rest encryption, key management, row/field security, automated personal-data masking, LSP, query debugger or Covenant Studio.

The legacy Python SQLite archive and C11 YNI frontend are preserved as compatibility components. Atlas does not route writes into them or claim they have been ported to Reaper. The current Atlas store is a bounded input contract and deterministic query evaluator. Production database status requires a separately implemented Reaper storage host capability, atomic transaction/recovery tests, durable event/audit semantics, migration protocol, security review and clean-checkout conformance.

## Run

~~~sh
python -m reaper apps/nexus/atlas.rpr
python -m reaper --engine vm apps/nexus/atlas.rpr
python -m reaper tests/reaper_nexus_contracts.rpr
python -m reaper --engine vm tests/reaper_nexus_contracts.rpr
~~~
