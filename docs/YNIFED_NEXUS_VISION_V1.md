# Ynifed Nexus — vision and architecture v1

**Status:** architecture baseline; staged implementation  
**Product:** Ynifed  
**Primary application language:** Reaper `.rpr`  
**Current increment:** catalogue model, normalized manifest validation, contract compatibility rules and NQL plan execution

## Vision

Ynifed is the durable coordination point for an ecosystem of independently owned software units. It records what exists, who owns it, how it changes, which interfaces it exposes, and which other units rely on those interfaces. The system should make repository topology and cross-repository agreements inspectable before a change is merged.

Ynifed is not a monolithic source repository and does not take ownership of peer implementations. A discovered service, library, application, migration, scheduled job, package, schema or configuration unit remains owned by its source repository. Ynifed stores an evidence-backed description and versioned agreements around it. Scanning is read-only; any later proposal to change a peer repository must be expressed as a reviewable pull request.

The five subsystems below are separate bounded responsibilities. Their shared model and event vocabulary make them composable without pretending that all five are already implemented.

## The five subsystems

### 1. Catalogue and accounting — Panopticon

The catalogue assigns a stable identity to each independently versioned unit. A record contains the source identity and revision, relative path, unit type, name, owner, version, lifecycle state, language, domain, criticality, maturity, build/test/documentation evidence, licence, dependencies, provided interfaces, consumed interfaces and names of required environment variables.

Only environment-variable names are stored. Secret values, token values, private keys and credential payloads are never catalogue fields. Source inspection is read-only. Incremental refreshes should update an existing identity rather than invent a second record for the same source/path/type tuple. Historical observations are retained so a query can reconstruct what was known at a selected time.

Discovery is evidence-driven. Package/build manifests, API descriptions, migrations, container and orchestration manifests, CI configuration, tests and project documentation can all be evidence for a unit boundary. A directory is not automatically a unit merely because it exists; evidence and a classifier decision are recorded separately.

**Current implementation:** Reaper validation for a bounded, normalized catalogue manifest; stable ID construction; metadata bounds; duplicate-ID, dangling-edge and dependency-cycle checks; deterministic priority sorting. There is not yet a local directory walker, remote GitHub client or GitLab/Bitbucket connector.

### 2. Contract centre — Covenant

A contract is a versioned object describing a provider interface and its guarantees. It records the provider, interface identity and version, schema digest, fields, operations, events and service-level bounds. A consumer separately declares only the fields, operations and events it actually requires.

A provider change is checked against those consumer requirements. If a consumer requirement disappears, the change is breaking for that consumer. A reduced surface with no known affected consumer is still classified as potentially breaking, not silently called compatible. The centre should later extract contract candidates from OpenAPI, AsyncAPI, protobuf, GraphQL and database schema sources, while preserving source provenance and reviewer ownership.

**Current implementation:** Reaper provider/consumer record validation, consumer-focused compatibility checks, affected-consumer listing and conservative change classification. Extraction, signature validation, persistent contract history and CI merge blocking are not implemented in this increment.

### 3. Database core — Chronicle

Chronicle is the persistence boundary for catalogue, contracts, events and audit history. The logical model is storage-independent: entities, contracts, relations, revisions and event offsets are typed records. The storage adapter must provide atomic commit, crash recovery, consistent snapshots, bounded reads and a history query at a chosen time or revision.

The long-term embedded/server design requires a write-ahead log, explicit transaction semantics, snapshot isolation, secondary indexes and deterministic recovery. The storage interface must permit replacing the first storage engine without changing the catalogue or query model. Graph links and nested contract documents are first-class logical data, not an excuse to couple the domain model to one physical index layout.

**Current implementation:** no new Reaper-native durable database engine is claimed. The repository's historical SQLite/WAL archive remains a compatibility subsystem and is not silently re-labelled as a Reaper implementation of Chronicle. A Reaper storage host capability and failure-test surface must be established before this subsystem can be migrated.

### 4. Query language and SQL adapter — NQL

NQL is the intended typed, pipeline-oriented query interface. Its logical operators consume and return bounded collections or graph views: filter, traverse dependency edges, select an historical observation, project fields, sort and limit. A deterministic plan representation is shared by the future NQL parser and any SQL compatibility translator.

The initial semantic priority is explicit ordering, bounded traversal, clear field names, no implicit type coercion and safe handling of nested contract data. SQL compatibility is a separate adapter, not the canonical authoring language. The adapter should later parse a documented PostgreSQL-like subset, translate it to the same intermediate plan, and reject unsupported semantics precisely. PostgreSQL wire protocol support and driver compatibility are separate release gates.

**Current implementation:** Reaper validates and evaluates a bounded NQL plan object. There is no textual NQL lexer/parser, general type checker, optimizer, SQL parser, PostgreSQL protocol server or ORM compatibility claim.

### 5. Database IDE — Covenant Studio

Covenant Studio is the editing and inspection surface over the same catalogue, contract and query APIs. It should provide an editor with diagnostics and completion, a schema and dependency graph explorer, a plan visualizer, migration comparison, historical navigation and consumer-aware refactoring. The web and desktop shells should share one product model and present the same capability/security boundaries.

An IDE operation must show its effects before applying them. A field rename should show affected providers and consumers before producing coordinated patches. Query inspection should show which units read or write the selected data. A visual diagram is a view of persisted schema and relations, never an independent source of truth.

**Current implementation:** existing Ynifed archive UI is legacy-compatible and not Covenant Studio. A new Reaper-backed Studio, LSP server for NQL/contract schemas and live plan debugger are not implemented.

## Shared model and event bus

Every catalogue entity has a stable ID derived from its source identity, normalized relative path and unit type. Records also carry a source revision, owner, semantic version, lifecycle state and observation time. Relations are explicit directed edges with a relation kind and provenance. Contracts carry their own stable ID and version, and consumers bind to contract IDs rather than matching names heuristically.

The logical event vocabulary is intentionally small:

| Event | Producer | Consumer responsibility |
|---|---|---|
| `source.observed` | source adapter | schedule bounded classification |
| `unit.discovered` / `unit.updated` | catalogue | update indexes and historical view |
| `relation.changed` | catalogue | refresh dependency graph and impact paths |
| `contract.proposed` / `contract.revised` | contract centre | validate schema and consumer requirements |
| `contract.breaking` | contract centre | produce affected-consumer evidence and CI result |
| `query.executed` | NQL engine | attach read/write lineage and plan metrics |
| `audit.appended` | every mutating subsystem | preserve an append-only audit sequence |

The first event implementation may be an in-process ordered queue. A durable event log and replay are required before describing it as a distributed event bus. Events carry an event ID, schema version, UTC timestamp, actor/capability, source revision, entity/contract references, correlation ID and outcome. Secrets and raw tokens are forbidden in event payloads.

## Security and trust boundaries

- Source repositories are read-only inputs to discovery.
- Remote access requires a narrowly scoped, explicitly supplied token in a host adapter. Token values are not copied into manifests, logs, Reaper source or audit payloads.
- The core Reaper logic is deterministic and receives data through bounded input records. It does not obtain ambient network or filesystem privileges.
- Every later write to an owned Ynifed data store is an explicit effect. Every peer-source change is a proposal and pull request, never a direct push to a peer's main branch.
- A rejected contract transition or malformed manifest must not partially update catalogue state.
- Audit hash chains provide tamper evidence only; without a trusted signing key and timestamp authority they are not proof of identity or time.
- Resource limits apply to input sizes, entity counts, relation depth, query steps and traversal work. Limit exhaustion fails closed.

## Delivery sequence and acceptance

1. **Catalogue foundation:** stable entity model, bounded manifest intake, local/Git provider design, embedded persistence, basic explorer. Acceptance requires repeatable discovery, unchanged source trees, identity stability, snapshot history and clean-environment tests.
2. **Contract centre:** contract extraction, provider/consumer checks, compatibility reports and CI action. Acceptance requires real fixtures and a merge-blocking workflow driven by a persistent contract graph.
3. **Storage core:** crash-safe log, transactions, snapshots, indexes and temporal reads. Acceptance requires interruption/recovery and property/failure tests.
4. **NQL:** grammar, parser, type/effect checks, plan IR and deterministic evaluator/optimizer. Acceptance requires grammar, diagnostics, semantic and differential plan tests.
5. **SQL adapter:** documented PostgreSQL-like subset, common IR translation, wire protocol and driver compatibility. Unsupported syntax must fail explicitly.
6. **Covenant Studio:** shared editor, LSP, schema/graph views, migration proposal and query debugger.
7. **Expanded discovery:** additional repository hosts and artifact types, provenance, ownership and license evidence.

A phase is complete only when its acceptance tests pass from a clean checkout. A document, manifest, static contract check or UI mock-up alone does not complete a phase.


## Database language boundary — Ynifed Data Language

The separate user-authorized .ynq profile is a database/storage-language experiment. It defines typed storage fields, explicit units/currencies, record completeness, local invariants, bounded record probes and source-oriented EXPLAIN. Its current C11 alpha parses and evaluates finite records embedded in the source document in memory.

This profile does not implement Chronicle's durable storage, WAL, MVCC, recovery, event log or snapshot service. It also does not replace or duplicate Reaper-owned Nexus application predicates, provider/consumer policy, workflows or NQL plan semantics. Reaper NQL remains the application query-plan surface; .ynq is not its parser or evaluator. A future connection requires a separately versioned storage API and runtime/recovery evidence.
