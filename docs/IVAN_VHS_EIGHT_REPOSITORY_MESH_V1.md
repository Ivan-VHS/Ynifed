# Eight-repository mesh participation: Ynifed

**Local owner:** Decision context archive, temporal graph, source bindings and audit trail.  
**Canonical mesh index:** [DAK federation registry](https://github.com/Ivan-VHS/DAK/blob/main/federation/ivan-vhs-ecosystem-mesh.v1.json).  
**Local machine-readable profile:** federation/ivan-vhs-ecosystem-mesh-peer.v1.json.

## Ownership

Ynifed owns decision snapshots, alternatives, lifecycle transitions, temporal relationships, archive records and audit verification.

## Exported capabilities

- ynifed.decision-snapshot — Versioned decision context, alternatives and lifecycle state (owner reference: docs/contract_architecture.md).
- ynifed.temporal-graph — Typed temporal relationships and source-context navigation (owner reference: docs/architecture.md).
- ynifed.audit-chain — Append-only integrity chain and audit verification (owner reference: README.md).

## Reciprocal peer links

The following are declared artifact/context relationships only. They are not proof that producer and consumer adapters are installed or that a runtime path is available.

| Peer | This repository may provide | This repository may receive | Channel | Status |
|---|---|---|---|---|
| dak | Decision snapshot IDs, alternatives, timelines and audit receipts | User-selected repository, commit, PR and test references | Local context handoff | Specified; runtime not certified |
| reaper | Decision snapshots, alternatives and accepted rationale | Source spans, diagnostic IDs and change-context references | Local source binding | Specified; runtime not certified |
| pytyliki | Decision context and snapshot references | Benchmark-run IDs, configuration and result provenance | Local context handoff | Specified; runtime not certified |
| oplague | Decision snapshots and lifecycle rationale | Inspection case IDs, package snapshots and evidence digests | Local context handoff | Specified; runtime not certified |
| ventusample | Decision snapshots and alternative references | Creative-session decisions, preset/seed references and render provenance | Local context handoff | Specified; runtime not certified |
| memento | Decision snapshot IDs and typed temporal relationships | Task/sticker links and user-managed reminder references | Local artifact/panel handoff | Specified; runtime not certified |

## Explicitly excluded direct edge

Ynifed does not establish a direct peer/runtime/build/native-ABI edge to Kaskad. Kaskad's mathematical definitions, claims and proofs remain its own authority; the permitted mathematical-artifact exchange is Reaper-mediated only. The system-level mesh records Kaskad as an independent node and preserves the Reaper–Kaskad relationship without creating a Ynifed–Kaskad shortcut.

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

This page and its JSON profile describe the intended exchange surface. The six peer relationships above remain specified and runtime-uncertified. They do not alter Ynifed's separate YNI v1 six-repository federation: its 30 directed non-self pairs and local read-only path semantics remain unchanged. Do not advertise any context relationship as operational until producer and consumer tests pass on exact pinned revisions.

**Integration principle:** exchange useful capabilities; never exchange ownership or implicit authority.
