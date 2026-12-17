# Ynifed — Decision Ledger Architecture

## Product identity

**Ynifed is a local-first decision and evidence ledger.** It captures why a decision was made, what alternatives were considered, which evidence supported it, who or what owns the follow-up, and whether later outcomes changed the decision.

The new organizing idea is **Decision Mesh**: decisions are connected by provenance and consequences, not by an unbounded collection of unrelated subsystems.

`Context → Alternatives → Evidence → Decision → Commitments → Outcome Review`

## Domain vocabulary

| Canonical name | Responsibility |
|---|---|
| **Decision Record** | Versioned decision, rationale, owner, status and effective date. |
| **Alternative Set** | Considered options and the reasons each was accepted or rejected. |
| **Evidence Link** | Source, snapshot, integrity hash and the claim it supports. |
| **Decision Graph** | Links between superseding, depending-on and invalidating decisions. |
| **Review Signal** | A due date or condition that should reopen a decision. |
| **YNI Manifest** | Versioned machine-readable federation and workspace declaration. |
| **YNQ** | A narrow domain query format for searching decision/evidence records. |
| **Archive Capsule** | Local persistence, revisions, export and recovery. |

## Scope correction

The repository currently brings together a decision archive, YNI federation manifests, a database-only YNQ alpha and several compiler/proof concepts. The redesign gives each concern a clear owner:

- Ynifed owns decision records, evidence provenance, the decision graph, local persistence, YNI manifests and YNQ query semantics.
- Reaper owns general-purpose programming-language grammar, compiler pipeline, type system and reusable IR. Ynifed should not maintain a competing general compiler or proof-language runtime; its YNQ syntax can be a Reaper language profile or a small dedicated parser until such integration is proven.
- MEMENTO owns tasks, memos, alerts and their lifecycle. Ynifed may reference a MEMENTO item as a commitment, but must not duplicate its task engine.
- Kaskad owns mathematical claim/proof status. Ynifed stores references to research evidence, not authoritative theorem records.

## Data and execution model

SQLite remains a valid local-first store. Records are versioned aggregates with explicit migration functions and an audit history. Optimistic concurrency prevents silent overwrites. The domain service owns validation and transactions; CLI, desktop, API and future federation adapters are projections over that service.

A query is parsed and validated before execution. Query execution is read-only by default; any future write command is a separate capability and transaction. Federation is explicit opt-in: no cloud synchronization is implied by a manifest, and local data remains local until a user authorizes export.

## First vertical slice

1. Normalize one Decision Record schema with stable IDs and migration tests.
2. Connect alternatives and evidence through typed references.
3. Build the Decision Graph for supersedes/depends-on/reopens relations.
4. Route CLI and Workbench through the same transactional domain service.
5. Keep YNI and YNQ boundaries documented; remove duplicate general compiler ownership only after call sites and tests are mapped.

## Invariants

- Every decision can be reconstructed from its record history.
- Evidence links identify the source and its version/hash where possible.
- A newer revision never silently erases the previous rationale.
- Local-first means no implicit network transmission.
- A task reference is not a second task record; a theorem reference is not a proof.


## Ivan-VHS portfolio architecture

This repository follows the [Ivan-VHS System Architecture v1](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_SYSTEM_ARCHITECTURE_V1.md). Its local layer and ownership map is recorded in [docs/IVAN_VHS_SYSTEM_ARCHITECTURE_V1.md](docs/IVAN_VHS_SYSTEM_ARCHITECTURE_V1.md), with the machine-readable profile at [.vhs/repository-architecture.v1.json](.vhs/repository-architecture.v1.json). These are architecture and path maps, not claims that every planned capability is already implemented.
