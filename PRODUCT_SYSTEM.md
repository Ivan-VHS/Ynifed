# Ynifed — Complete Product System

## Product boundary

**Ynifed** is a local-first decision and evidence ledger. Its target primary application is **Ynifed Workbench**; the existing `apps/nexus/ynifed_nexus.rpr` is a Reaper-based catalogue preview, not yet a complete desktop decision environment. The project captures why decisions were made, which alternatives were considered, what evidence supported them and what later outcomes may reopen them.

## Canonical application stack

```text
Ynifed Workbench — inbox, decision graph, evidence and review centre
  ├─ Decision Inbox
  ├─ Alternative Compare
  ├─ Evidence Ledger
  ├─ Decision Graph
  ├─ Review Signals
  └─ Archive Capsule
Application services — intake, validation, linking, review and export
Domain frameworks — Decision Record, Alternative Set, Evidence Link, YNI and YNQ
Query layer — domain-specific YNQ parser / Reaper profile integration
Persistence — local database, versioned records, migrations and audit history
Adapters — files, import/export, optional connectors and desktop presentation
Helper tools — manifest validator, archive verifier, migration checker
```

## Main application and helper tools

- **Ynifed Workbench** is the intended primary interface and single project centre.
- **Nexus** is the current catalogue-preview command surface; keep its maturity clearly labelled.
- **Decision Inbox** validates new records and assigns stable identity.
- **Alternative Compare** records accepted and rejected options with reasons.
- **Evidence Ledger** stores source, snapshot, integrity hash and supported claim.
- **Decision Graph** links dependent, superseding and invalidating decisions.
- **Review Signals** identify due dates or conditions that should reopen a decision.
- **Archive Capsule** owns local persistence, revisions, export and recovery.
- **YNQ tools** provide narrow domain queries and must not become a second general-purpose language.

## Frameworks and data contracts

Decision records are versioned aggregates with explicit owner, status and effective date. State changes are validated and audited. SQLite is an acceptable local-first store. Migrations are deterministic and atomic; unsupported schema versions fail with a useful diagnostic. Unknown fields are preserved only when safe.

Reaper owns general language grammar, compilation and reusable IR. MEMENTO owns task, memo and alert lifecycle. Kaskad owns mathematical claim and proof status. Ynifed stores links to those artifacts without copying or redefining their domain semantics.

## Visual and interaction system

Use the existing `design-system/` tokens and Ivan-VHS black / white / yellow identity. Keep decision rationale, evidence quality, ownership, status and follow-up visually separate. Every evidence-backed assertion should open its provenance. Review state must be clear in text and not color alone. Provide export, local backup, keyboard-first navigation, accessible tables and explicit conflict/migration states.

## Completion gates

A feature is complete only when record schema, validation, persistence, migration, audit behavior, UI or CLI surface, tests and documentation agree. A decision cannot silently mutate its evidence; a stale or missing source is visible. The full Workbench remains a target until its actual launch surface and end-to-end workflows are implemented and verified.
