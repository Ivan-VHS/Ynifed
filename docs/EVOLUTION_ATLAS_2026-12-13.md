# Ynifed — Decision Mesh Evidence Atlas 2026

> **Status:** design/content proposal dated 2026-12-13. This document does not claim the proposed capabilities are already implemented or released.

![Ynifed — Decision Mesh Evidence Atlas 2026](EVOLUTION_ATLAS_2026-12-13.svg)

## Purpose and decision

Ynifed remains the local-first decision and evidence ledger. The Decision Mesh connects records by provenance and consequences while preserving clear ownership of the YNI manifest, YNQ query language and compiler integration.

**Design thesis:** Preserve why a decision was made, what would invalidate it and what happened next.

## Proposed capability package

### 1. Decision Record Lifecycle

Model draft, reviewed, active, superseded, reopened and archived as explicit states. Keep immutable revisions and stable identity; record owner, effective date, context, options, rationale and review date.

**Acceptance direction:** Changing a decision creates a revision/event; it does not erase prior rationale.

### 2. Evidence Provenance

Attach each source with URI or local path, retrieval time, content hash, source type, publisher when known and the exact claim supported. Mark evidence stale or unavailable without deleting the snapshot.

**Acceptance direction:** A source link alone does not prove the current remote page is unchanged.

### 3. Decision Graph and Review Signals

Link `depends_on`, `supersedes`, `invalidates` and `informs` relationships. Detect cycles and show downstream decisions that may need review when an assumption changes.

**Acceptance direction:** A graph edge explains impact; it does not automatically rewrite decisions.

### 4. YNI and YNQ Boundary

Keep YNI focused on typed federation/workspace manifests and YNQ on bounded data queries. Define schemas, limits, deterministic diagnostics and version negotiation.

**Acceptance direction:** YNQ must not become a general-purpose arbitrary code execution surface.

### 5. Evidence Export and Interop

Create portable decision bundles with manifests, revisions, evidence references, hashes and redaction metadata. Integrations reference external tasks or PRs by identity instead of copying mutable state.

**Acceptance direction:** External synchronization remains explicit and user-visible; the local archive does not secretly poll connected services.

## Versioned contracts to define

- `decision-record.v1` includes identity, revision, context, alternatives, rationale, owner, status and effective date.
- `evidence-link.v1` includes source snapshot, hash, retrieval time, supported claim and validity notes.
- `decision-edge.v1` defines typed relationships and cycle policy.
- `review-signal.v1` declares a date or condition and the record/assumption it affects.
- `yni-manifest.v1` and `ynq-query.v1` remain versioned and bounded; validators reject unsafe execution requests.

## Verification and quality gates

1. Migration tests proving old decisions remain recoverable and revisions are monotonic.
2. Graph tests for cycles, supersession chains and invalidation propagation.
3. Evidence tests for missing source, hash mismatch, stale timestamp and local-only attachments.
4. Deterministic YNQ parser/executor tests for limits, types and invalid predicates.
5. Export/import round trips including redaction and unsupported-version behavior.
6. Optimistic concurrency tests for simultaneous edits.
7. Integration tests proving linked PR/task IDs do not become duplicated internal state.

## Non-negotiable boundaries

- Ynifed owns decisions and evidence provenance, not reminders or GitHub merge execution.
- Reaper owns general-purpose language grammar and compiler implementation.
- MEMENTO may hold a follow-up reminder linked to a decision, but does not mirror its rationale.

**Cross-repository ownership:** SAM owns GitHub merge state; MEMENTO owns personal reminders; Reaper owns general compiler semantics. Ynifed remains the canonical decision/evidence ledger.

## Visual and product surfaces

The companion SVG is an architectural map for documentation, release notes and review discussion. It is deliberately labeled as a proposal. Before publishing product screenshots or feature claims, replace conceptual elements with captures from a verified build. Keep diagrams accessible, version-controlled and consistent with source contracts.

Recommended follow-on visual set:
- component map showing ownership and data flow;
- state-machine view for the primary lifecycle;
- diagnostic/evidence example with realistic values;
- storyboard for the main desktop/CLI workflow;
- verification map showing which claims are actually covered.

## Delivery sequence

1. Freeze record/evidence/edge schemas and lifecycle transitions.
2. Implement provenance capture and graph review signals.
3. Add deterministic export/import plus a bounded YNQ query slice.

## Release readiness checklist

- [ ] Each proposed feature has an owner and bounded acceptance criterion.
- [ ] Existing canonical contracts and project terminology are reused where possible.
- [ ] No unsupported capability is described as shipped, stable or production-ready.
- [ ] Negative tests cover missing, stale, malformed and ambiguous inputs.
- [ ] The diagram matches the implementation boundary and has accessible text.
- [ ] CI, independent review, rights/licensing and release evidence are checked before public release.
- [ ] The default branch remains unchanged until review and required checks pass.

## Change policy

This atlas is additive. It does not silently replace existing architecture, licenses, API contracts, release workflows or safety policy. If an existing normative document conflicts with a proposal here, resolve the conflict explicitly and update the canonical source first.

---
*Prepared for the Ynifed repository by the Ivan-VHS ecosystem content pass.*
