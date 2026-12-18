# Ynifed — System Core

**Ynifed** is a local-first decision and evidence ledger. Its organizing model is **Decision Mesh**: decisions connect through provenance and consequences, not through duplicated domain engines.

```text
Context → Alternatives → Evidence → Decision
        → Commitments → Outcome Review
```

## Compact domain model

| Core record or service | Responsibility |
|---|---|
| **Decision Record** | Versioned decision, rationale, owner, status and effective date. |
| **Alternative Set** | Options considered and reasons accepted/rejected. |
| **Evidence Link** | Source/version/hash and the claim it supports. |
| **Decision Graph** | Supersedes, depends-on and invalidates relationships. |
| **Review Signal** | Date/condition that should reopen a decision. |
| **YNI Manifest** | Typed, versioned repository/workspace federation declaration. |
| **YNQ** | Bounded domain query for decision/evidence records. |
| **Archive Capsule** | Local persistence, revisions, export and recovery. |
| **Workbench / CLI** | Views over the same transactional domain service. |

## Data and execution

SQLite is a local-first store. Records are versioned aggregates with explicit migrations and audit history; optimistic concurrency prevents silent overwrite. The domain service owns validation and transactions. Desktop, CLI and import/export adapters are projections over it. Queries parse and validate before read-only execution. Any future write command requires a separate capability and transaction. Federation is explicit opt-in; a manifest never implies cloud sync.

## Scope and ownership

Ynifed owns decisions, alternatives, evidence provenance, decision graph, local archive, YNI and YNQ semantics. Reaper owns general-purpose language grammar, compiler, type system and reusable IR; YNQ can remain a narrow parser/profile until integration is proven. MEMENTO owns tasks/memos/alerts; Ynifed may link commitments but never duplicate their lifecycle. Kaskad owns mathematical claim/proof status; Ynifed stores references, not authoritative theorem records.

## Verification and invariants

Require schema and migration tests, transaction/optimistic-concurrency tests, audit reconstruction, archive integrity, import/export and read-only query tests. The Workbench remains a target until its end-to-end decision flows are implemented and verified.

- Decisions are reconstructable from history.
- Evidence links retain source provenance and version/hash where available.
- New revisions never erase prior rationale.
- No implicit network transmission.
- A reference to a task or theorem is not a duplicate task or proof.
