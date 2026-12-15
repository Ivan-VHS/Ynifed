# Ynifed Workbench — Application Layers 2026

**Scope:** complete the local-first decision and evidence product. Ynifed links to task, mathematical-proof and context systems; it does not replace MEMENTO or Kaskad.

## Product surfaces

1. **Decision Inbox.** Quick capture, incomplete-record triage, source intake, review reminders and a queue of decisions awaiting evidence.
2. **Decision Canvas.** Structured question, context, owner, scope, deadline, status, rationale and immutable revision history.
3. **Alternative Compare.** Side-by-side options, criteria, constraints, trade-offs, unknowns and weighted scoring with visible weights. Never hide rationale behind a single score.
4. **Evidence Ledger.** Source links, attachments, confidence/quality labels, dates, provenance, contradictions and notes. Distinguish fact, estimate, assumption and opinion.
5. **Decision Graph.** Links between prior decisions, dependencies, superseded choices, risks and follow-up outcomes. Detect cycles and orphaned references.
6. **Review Signals.** Triggers based on dates, changed assumptions, expired evidence or linked-event state. Reminders are suggestions, not silent decision changes.
7. **Archive Capsule.** Versioned export, integrity verification, migration preview and restore to a new revision; offer encryption at rest only where the platform provider is verified.
8. **Workspace and settings.** Saved views, filters, templates, keyboard shortcuts, privacy, accessibility, localization and support bundle.

## Domain contracts

Versioned decision, alternative, criterion, evidence link, relationship, review trigger, decision revision, audit event and archive capsule. Every state transition records actor/source, timestamp, previous revision and validation result. Import and migrations are deterministic and atomic.

## User journeys

- Capture → validate required fields → add alternatives → attach evidence → compare → record decision → schedule review.
- Revisit → inspect trigger → compare original assumptions with new evidence → preserve previous revision → supersede or reaffirm.
- Export → select scope → redact private fields → produce manifest/checksum → verify import in a clean workspace.

## Integration boundaries

Reaper owns general language semantics and Nexus query runtime; MEMENTO owns tasks/memos/alerts; Kaskad owns mathematical claims/proofs. Ynifed links their stable identifiers and evidence URLs without copying or redefining authoritative records. Default operation is local-first; no server sync is implied.

**Definition of complete:** a user can create, reason about, audit, revise, search, export and recover a decision with full evidence lineage and no loss of prior rationale.