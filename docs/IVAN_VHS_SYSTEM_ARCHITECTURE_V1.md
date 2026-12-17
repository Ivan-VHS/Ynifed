# Ynifed — Ivan-VHS repository architecture profile

**Portfolio:** Ivan-VHS  
**Product:** Ynifed  
**Primary domain:** decision records, evidence provenance, temporal graph and local archive  
**Architecture mode:** knowledge_system  
**Local centre:** Decision Mesh

This profile adapts the [Ivan-VHS System Architecture v1](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_SYSTEM_ARCHITECTURE_V1.md) to this repository. It is an ownership and path map, not a completion claim. The machine-readable record is [.vhs/repository-architecture.v1.json](../.vhs/repository-architecture.v1.json). Naming follows the [Ivan-VHS Naming Standard v1](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_NAMING_STANDARD_V1.md).

## Local centre

Capture decisions, alternatives, evidence, commitments and outcomes as versioned local-first records.

This repository remains authoritative for its domain. Peer contributions are reviewed and adapted; they do not create hidden runtime dependencies or transfer domain ownership.

## Layer map

| Layer | Fit / state | Existing path anchors | Responsibility |
|---|---|---|---|
| foundation | native / mapped | src/, native/ | Stable IDs, checked record values and deterministic graph primitives. |
| contracts | native / mapped | schemas/, integrations/, federation/ | Decision records, evidence links, YNI manifests and archive contracts. |
| systems | native / mapped | database/, native/, src/ | Archive, decision graph, temporal relations and query services. |
| frameworks | adapted / mapped | language/, native/ | Bounded YNI/YNQ parsing and contract validation. |
| subroutines | native / mapped | integrations/, federation/ | Evidence ingestion, export, migration and impact-trace operations. |
| applications | adapted / mapped | apps/ | Decision/archive workbench projections. |
| tools | native / mapped | tools/, scripts/ | Manifest validation, archive inspection and reproducible export. |
| design | adapted / mapped | design-system/ | Decision graph, provenance and archive presentation. |
| coordination | native / mapped | federation/, integrations/ | Declared peer links and read-only impact traces. |
| flagship | adapted / mapped | apps/ | Decision ledger/workbench composition. |
| delivery | native / mapped | CMakeLists.txt, pyproject.toml, tests/ | Archive compatibility, parser, migration and federation conformance. |

**Mapping semantics:** “mapped” means the listed path anchor exists in the repository tree. It does not certify implementation completeness, coverage or runtime behavior. “planned” and “not applicable” are deliberate decisions. No placeholder folders are created merely to imitate another repository.

## Peer contribution routes

- **Reaper — incoming, candidate:** General language semantics and shared federation policy.
- **Pytyliki — incoming, candidate:** Bounded native graph/hash and parser mechanisms where justified.
- **OPlague — incoming, candidate:** Read-only device/package evidence receipts.
- **VentuSample — incoming, candidate:** Session and render receipts as provenance artifacts.
- **DAK — incoming, candidate:** Boot, ABI and OS-service evidence artifacts.
- **Kaskad — incoming, candidate:** References to mathematical claims and proof evidence, not copied theorem records.
- **MEMENTO — outgoing, candidate:** Typed commitment references to canonical tasks and reminders.
- **SAM — incoming, candidate:** Merge decisions and immutable host outcome receipts.
- **Kungen — incoming, candidate:** Curriculum revision rationale and source references.

Every transfer requires source/owner inspection, provenance and license review, compatibility analysis, adaptation, tests and a recorded ownership decision. Existing federations and language boundaries remain authoritative until explicitly versioned.

## Local guardrails

- Ynifed owns its archive and federation semantics.
- Preserve the existing six-repository, 30 directed-pair boundary unless canonical policy is versioned first.
- A declared relationship is not an installed runtime dependency.
- No network, credential, repository-write, device or driver operation is implied by a local manifest.

## Next implementation gate

1. Audit mapped paths against source, tests, workflows and current feature evidence.
2. Select one end-to-end domain vertical slice and make its canonical service/record the source of truth.
3. Validate contracts and dependency direction in CI.
4. Connect applications and tools to canonical services without duplicating domain behavior.
5. Accept peer contributions individually with provenance and conformance evidence.

“100%” is reserved for acceptance criteria verified against implementation, tests, build, packaging and supported-environment evidence.
