# Ynifed — Ecosystem Boundary Contract

**Status:** architectural boundary policy, 2026-12-16. This document defines ownership and exchange rules; it does not claim that every planned compiler or connector is production-ready.

## Product responsibility

Ynifed owns the local-first decision and evidence ledger: decision records, alternatives, rationale, source provenance, commitments, review signals, and outcome history. YNI federation manifests and the narrow YNQ query surface remain Ynifed-owned contracts.

## Ynifed owns

- Versioned decision records, alternatives, rationale, status, ownership, and review history.
- Evidence references, provenance, integrity metadata, and links between claims and supporting material.
- Decision graphs and the lifecycle of superseding, depending-on, or invalidating decisions.
- YNI federation/workspace manifests and the Ynifed Data Language (YNQ) within its declared scope.
- Decision-specific validation, query, import/export, and archive workflows.

## Ynifed does not own

- Task, memo, and alert lifecycle — MEMENTO owns RIFT records.
- General-purpose language semantics and compiler infrastructure — Reaper owns those; Reaper may host language integrations.
- Repository merge eligibility and GitHub auto-merge actuation — SAM owns those.
- Operating-system and desktop services — DAK owns those.
- The domain data or algorithms of Kaskad, Pytyliki, OPlague, VentuSample, or Kungen.

## Approved integration boundaries

| Peer | Permitted exchange | Ownership rule |
|---|---|---|
| MEMENTO | Stable task/memo/alert references attached to a decision | MEMENTO owns the task record; Ynifed owns the decision |
| Reaper | Explicit YNQ/YNI language tooling and compiler integration | Reaper owns general language semantics; Ynifed owns domain query meaning |
| SAM | PR/issue references and merge-decision evidence links | SAM owns merge decisions and queue lifecycle |
| DAK | Local storage, identity, and application capability interfaces | DAK owns platform services; Ynifed owns decision data |

These are permitted integration directions, not claims that adapters are already implemented.

## Evidence and decision invariants

1. A decision is not a task, and a task is not a decision; link them by stable identifiers.
2. Evidence retains source, capture/version context, integrity metadata, and the claim it supports.
3. A decision's state and review history are versioned and auditable.
4. Definitions, assumptions, evidence, inference, and decision are labelled separately.
5. Missing, stale, or invalidated evidence must remain visible and may trigger review; it must not be silently replaced.
6. YNI federation and YNQ inputs are validated against explicit schemas and bounded query capabilities.

## Cross-repository change gates

A shared feature must state which repository owns the canonical record, preserve provenance across references, validate manifest/query versions, test migration and invalidation paths, and avoid duplicating task state or merge state.

## Change acceptance

A cross-project change is ready only when decision/evidence ownership is unambiguous, YNI/YNQ contracts are versioned, provenance is preserved, incompatible schema versions fail visibly, and no external repository becomes a second source of truth for Ynifed decisions.
