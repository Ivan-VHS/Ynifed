# Ynifed — Identity Profile

## Product truth
Ynifed is an **engineering decision archive and polyglot contract workspace**. The repository combines a local Python/SQLite decision archive with separately bounded YNI federation-manifest language, Ynifed Data Language (`.ynq`), Reaper-owned Nexus application/query surfaces and a limited Ynifed-Core compiler prototype. These are not one undifferentiated runtime.

## Visual identity: Decision Mesh
- **Metaphor:** a decision ledger whose cards connect through evidence, dependencies and later outcomes.
- **Palette:** Ledger Navy `#0E1B3B`; Archive Parchment `#EADFC7`; Evidence Mint `#6CB9AD`; Deliberation Lilac `#B5A2EA`; Revision Copper `#D68958`.
- **Geometry:** branching paths, numbered ledger cards, source pins and explicit relationship connectors.
- **Typography:** humanist sans for decisions and long explanations; monospaced identifiers for records, graph edges, source paths and language tokens.
- **Graphic signature:** a split decision node feeding three evidence-linked cards. No shared badge or mascot from other repositories.

## Verified product map
- **Decision lifecycle:** Context → Alternatives → Evidence → Decision → Commitments → Outcome Review.
- **Decision Archive:** local Python/SQLite persistence and versioned exports; `desktop/ynifed_desktop.py` is the Workbench UI.
- **YNI v1:** C11 federation-manifest language for repository identity and typed relationships.
- **Ynifed Data Language:** bounded `.ynq` data/query surface.
- **Ynifed Nexus:** Reaper application/query layer at `apps/nexus/ynifed_nexus.rpr`; the core compiler remains a limited prototype.
- **Named utilities:** `scripts/build.sh`, `scripts/test.sh`, `scripts/backup.sh`, `scripts/verify_ivhs_brand.py`.
- **Repository areas present:** `src/`, `language/`, `apps/nexus/`, `database/`, `desktop/`, `native/`, `federation/`, `integrations/`, `tests/`, `tools/`, `scripts/`, `docs/`.
- **Workflow files present:** `ci.yml`, `native-c11-hardening.yml`, `native-language-support.yml`, `native-polyglot-conformance.yml`, `release.yml`, `sam-ecosystem.yml`.

## Accuracy boundaries
- The decision archive remains local-first; no server synchronization is represented.
- YNI, YNQ, Nexus and the compiler prototype remain separate surfaces with their own implementation boundaries.
- A workflow file is not evidence of a successful run. No test count, coverage percentage, adoption metric or compiler-completeness claim is invented.

## Asset isolation
The Decision Mesh identity, branching-ledger geometry and navy/parchment/mint/lilac palette belong only to Ynifed. Do not share its node artwork with SAM or Kaskad.

## Evidence reviewed
`README.md`, `ARCHITECTURE.md`, `CONTROL_CENTER.md`, repository tree on `main`, and the listed workflow paths. Default branch: `main`.
