# Eight-repository mesh participation: Ynifed

**Local owner:** Decision context archive, temporal graph, source bindings and audit trail.  
**Canonical mesh index:** [DAK federation registry](https://github.com/Ivan-VHS/DAK/blob/main/federation/ivan-vhs-ecosystem-mesh.v1.json).  
**Local machine-readable profile:** `federation/ivan-vhs-ecosystem-mesh-peer.v1.json`.

## Ownership

Ynifed owns decision snapshots, alternatives, lifecycle transitions, temporal relationships, archive records and audit verification.

## Exported capabilities

- `ynifed.decision-snapshot` — Versioned decision context, alternatives and lifecycle state (owner reference: `docs/contract_architecture.md`).
- `ynifed.temporal-graph` — Typed temporal relationships and source-context navigation (owner reference: `docs/architecture.md`).
- `ynifed.audit-chain` — Append-only integrity chain and audit verification (owner reference: `README.md`).

## Reciprocal peer links

| Peer | This repository may provide | This repository may receive | Channel | Status |
|---|---|---|---|---|
| dak | Decision snapshot IDs, alternatives, timelines and audit receipts | User-selected repository, commit, PR and test references | Local context handoff | Specified; runtime not certified |
| reaper | Decision snapshots, alternatives and accepted rationale | Source spans, diagnostic IDs and change-context references | Local source binding | Specified; runtime not certified |
| pytyliki | Decision context and snapshot references | Benchmark-run IDs, configuration and result provenance | Local context handoff | Specified; runtime not certified |
| oplague | Decision snapshots and lifecycle rationale | Inspection case IDs, package snapshots and evidence digests | Local context handoff | Specified; runtime not certified |
| ventusample | Decision snapshots and alternative references | Creative-session decisions, preset/seed references and render provenance | Local context handoff | Specified; runtime not certified |
| kaskad | Decision trail and rationale references | Claim IDs, proof status and source provenance as read-only context | Stable IDs + local context reference | Specified; runtime not certified |
| memento | Decision snapshot IDs and typed temporal relationships | Task/sticker links and user-managed reminder references | Local artifact/panel handoff | Specified; runtime not certified |

## Required boundaries

- This repository remains authoritative for its own source code, schemas, tests, data and release.
- A peer may consume only the published contract/artifact, not private implementation state.
- Every runtime connection requires an owner-side adapter, a consumer-side adapter and exact-revision conformance evidence.
- No peer code is loaded or executed implicitly. Local tools are invoked only through their documented user-space boundary.
- Hardware/device operations remain read-only unless a separate owner-reviewed contract explicitly states otherwise.
- Audio generation and DSP implementation are owned only by VentuSample.
- Kaskad retains exclusive authority over mathematical definitions, proofs, claim identifiers and evidence classifications.
- User-owned state changes require an explicit gesture, validation and a recovery receipt.

## Verification status

This page and its JSON profile describe the intended exchange surface. They do not prove that all seven peer adapters or the corresponding runtime paths are implemented. The machine-readable profile deliberately records `specified_not_runtime_certified`. Do not advertise a link as operational until producer and consumer tests pass on exact pinned revisions.

**Integration principle:** exchange useful capabilities; never exchange ownership or implicit authority.
