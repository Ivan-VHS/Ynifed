# Ynifed — Competitive Readiness and Release Qualification

**Baseline:** 2026-12-15. This plan treats the archive, YNI, YNQ, Nexus and proof compiler as distinct components with separate maturity. It does not describe the catalogue preview as a finished decision workstation.

## Product promise

Ynifed Workbench should help a user capture a decision, compare alternatives, attach evidence, track revisions, review a decision later and export/restore the record without losing provenance. It is a local-first decision and evidence ledger, not an all-purpose task manager or a replacement for MEMENTO.

## Current documented scope

The repository describes a Python/SQLite decision archive, versioned exports, revision history and append-only SHA-256 audit chain; a C11 YNI repository/federation manifest language and bounded graph tracer; a database-oriented YNQ language alpha; a Reaper-owned Nexus catalogue/query layer; and a supported subset of the Ynifed-Core contract-proof prototype. These do not share one execution model. YNQ is not a durable general-purpose database engine.

## P0 — Make the decision record dependable

- Define a stable versioned decision schema: identity, question, context, alternatives, selected option, rationale, owner, timestamps, status, source/evidence links and review date.
- Validate lifecycle transitions and reject stale writes using optimistic revision checks.
- Make archive writes atomic; test crash/interruption during save and migration.
- Verify audit-chain continuity and explain clearly that an unkeyed hash chain is not a digital signature.
- Provide deterministic export/import, backup and restore with collision and schema-version handling.

**Acceptance:** create → revise → compare → close/reopen → export → restore preserves identity, revision history, evidence links and audit verification.

## P0 — Build the actual Workbench journey

The documented desktop Workbench should expose an inbox, decision detail, alternative comparison, evidence ledger, timeline and archive review. The current Nexus catalogue preview must remain labelled as a preview until those workflows exist and pass tests.

Add clear empty, unsaved, stale-revision, invalid-import, backup-failure and recovery states. Use local storage defaults and explain where the data is stored.

## P1 — Keep component boundaries clear

- Reaper owns general language semantics and the Nexus query plan.
- MEMENTO owns tasks, memos and alerts.
- Kaskad owns mathematical claims and proof status.
- Ynifed links those records through stable external references; it does not reimplement their domain models.
- YNI remains a bounded manifest/graph format; it does not authenticate to Git hosting or mutate remote repositories.
- YNQ remains an alpha until persistence, transaction, concurrency and migration semantics are implemented and tested.

## P1 — Make evidence useful

Allow evidence links to identify source, author/provider, capture time, content hash, confidence/review state and the decision claim they support. Clearly distinguish missing evidence, conflicting evidence and a reviewed conclusion. Add an export renderer that preserves these distinctions.

## Release gate

- [ ] Decision schema and lifecycle are versioned.
- [ ] Atomic persistence and stale-write rejection pass tests.
- [ ] Backup/restore and import/export round trips pass.
- [ ] Audit verification is documented with its cryptographic limits.
- [ ] Nexus and YNQ implementation boundaries are explicit.
- [ ] Clean install and primary decision workflow pass.
- [ ] Local-first storage and privacy boundaries are explained.

## Metrics

Track first-decision completion, revision conflict handling, backup/restore success, audit verification rate, evidence-link completeness, migration success and user-reported record-loss incidents. Do not claim cloud synchronization or enterprise collaboration until those services and conflict semantics exist.
