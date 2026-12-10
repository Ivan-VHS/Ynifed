# Ynifed Workbench — Folder Command Deck

**Purpose:** capture, review, version and audit engineering decisions in the local desktop archive.

**Maturity:** Python/SQLite local-first decision archive with a Windows Workbench. YNI and Ynifed-Core are separate tools; they do not share the archive's execution model.

## Three-region layout

| Region | Responsibility | Contents |
|---|---|---|
| **Left — Capability Index** | Navigate projects, records and review views | Project archive, timeline, alternatives, context, source references, revision history and audit |
| **Center — Context Workbench** | Create or revise one decision | Decision statement, project, context, alternatives, evidence, lifecycle and optimistic base revision |
| **Right — Live State, Schema & Execution Log** | Show stored state, version and integrity evidence | SQLite revision, export schema, audit-chain state, source references and save/validation result |

## Capability Index

- **Decision capture:** structured decision statement, alternatives, context, lifecycle and source references.
- **Project timeline:** chronological review of records and changes.
- **Revision history:** inspect previous record revisions.
- **Optimistic save:** reject stale writes when the currently stored revision differs from the editor's base revision.
- **Export:** emit versioned structured records and EVSP serialization.
- **Audit:** verify append-only SHA-256 chain linkage; this is integrity linkage, not a digital signature.
- **YNI graph tool:** validate and trace bounded declared repository relationships; it does not fetch repository content.
- **Ynifed-Core:** check a constrained .ynf function-contract subset through the optional proof adapter; unsupported syntax is rejected.

## Context Workbench

Before saving, show the selected record ID, current stored revision and revision loaded into the editor. If optimistic comparison fails, keep the draft visible and require refresh/reconciliation; never silently overwrite a concurrent decision. Source references are metadata and must not be represented as authenticated remote facts.

## Live State, Schema & Execution Log

- **Observed:** local SQLite records, stored revision, audit-chain verification and source-reference text.
- **Derived:** timeline ordering, filters, query summaries and revision-difference display.
- **Pending:** server synchronization, remote GitHub authentication/fetching, cross-device conflict handling and independently checkable proof certificates.
- **Unknown:** remote repository state, digital signature/non-repudiation and proof obligations not emitted by the supported solver.

## Safety and semantic boundary

YNI validates declared graph structure; it does not inspect repository source or mutate remote repositories. Ynifed-Core's PROVEN result binds to source hash and proof configuration but is not an independently checkable proof certificate. UNKNOWN, timeout, unavailable solver and unsupported syntax must never be promoted to pass.

## Verification status

Run Python archive/desktop tests, native C11 YNI validation/tests and Ynifed-Core proof checks separately. A successful local archive audit does not prove YNI graph correctness or a function contract.
