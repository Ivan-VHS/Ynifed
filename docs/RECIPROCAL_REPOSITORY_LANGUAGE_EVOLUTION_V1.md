# Reciprocal repository-language evolution — Ynifed

**Local profile:** `.vhs/reciprocal-evolution.v1.json`  
**Canonical rule:** [Reaper Reciprocal Repository-Language Evolution v1](https://github.com/Ivan-VHS/Reaper/blob/main/docs/RECIPROCAL_REPOSITORY_LANGUAGE_EVOLUTION_V1.md)

## Repository ownership

Decision snapshots, durable rationale, lineage and temporal context. Ynifed is not a fifth executable language.

## Two-way enrichment

**Repository → language**

- Decision state, provenance, temporal diff, lifecycle and evidence relationships enrich Reaper's source-level workflow contracts, snapshot APIs and typed data models.
- Stable domain invariants are distilled; user rationale and recorded facts remain data.

**Language → repository**

- Reaper's typed contracts, deterministic snapshots, reconciliation and explicit source lineage become native capture and review workflows.
- Any host adapter remains a documented compatibility boundary until a native replacement passes parity tests.

## Preservation boundaries

- Do not treat .yni/.ynf records as an executable general-purpose language or add a new runtime merely to satisfy this standard.
- Do not alter historical decisions, evidence or source provenance through a language migration.
- Keep adapters inspectable, deterministic and replaceable; no implicit network or external side effects.

## Task rule

For every non-trivial task, inspect both directions before coding. Adapt useful invariants to the receiving language and architecture; never copy blindly or duplicate ownership. When a missing language feature blocks safe native implementation, evolve the owning language in the same task where feasible, add native positive/negative/boundary tests, then use the feature. Keep implementation maturity honest, effects explicit, peer calls versioned and security boundaries bounded. Record why a transfer is not applicable instead of creating decorative abstractions.

Each cross-boundary change records donor, receiver, direction, owner, adaptation, maturity before/after, source and test anchors, security/effect boundary and parity evidence. The Reaper 500,000-character production-source gate applies only to qualified Reaper `.rpr` code; it is not a padding target here.
