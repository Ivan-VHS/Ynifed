# Ynifed — Complete Product System

## Product identity and main application

**Ynifed** is a local-first decision and evidence ledger. Its intended main application is **Ynifed Workbench**. The existing `apps/nexus/ynifed_nexus.rpr` is a catalogue preview, not yet a complete desktop decision environment.

## Complete stack

```text
Ynifed Workbench — inbox, decision graph, evidence and review centre
  ├─ Decision Inbox
  ├─ Alternative Compare
  ├─ Evidence Ledger
  ├─ Decision Graph
  ├─ Review Signals
  └─ Archive Capsule
Application services — intake, validation, linking, review and export
Domain frameworks — Decision Record, Alternative Set, Evidence Link, YNI, YNQ
Query layer — YNQ parser and Reaper profile integration
Persistence — local database, versioned records, migrations and audit history
Adapters — files, import/export and optional connectors
Helper tools — manifest validator, archive verifier and migration checker
```

## Contracts and visual system

Records have stable identity, status, owner, effective date and evidence links. State changes are validated and audited; migrations are deterministic and atomic. Reaper owns general language semantics; MEMENTO owns tasks/memos/alerts; Kaskad owns mathematical claims/proofs. Ynifed links those artifacts without redefining them. Use shared Ivan-VHS black / white / yellow tokens and keep rationale, evidence quality, ownership and status explicit.

## Completion gates

Every feature needs schema, validation, persistence, migration, audit, interface, tests and docs. Workbench remains a target until its launch surface and end-to-end flows are implemented and verified.
