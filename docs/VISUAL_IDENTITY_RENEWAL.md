# Visual Identity Renewal — Ynifed

> Status: **Design foundation / proposal**. This document does not claim that all application surfaces or historical assets have already been migrated.

## Identity direction

**Decision Mesh** — a local-first map of decisions, alternatives, evidence and consequences. Visual motifs: provenance threads, timeline axes, calm ledger surfaces and deliberate relationship diagrams.

## Visual principles

1. Establish an ownable silhouette, distinctive mark geometry, icon family and layout rhythm.
2. Define a product-first accent palette with accessible semantic roles; keep the Ivan-VHS parent signature subtle rather than cloning a shared skin.
3. Use a clear display / interface / technical typography hierarchy.
4. Use original diagrams and truthful screenshots of implemented behavior; label concepts as concepts.
5. Use motion to communicate state, focus and causality; respect reduced-motion preferences.
6. Build in keyboard access, visible focus, scalable type, contrast, non-color status cues and localization.
7. Share engineering standards, not a single visual skin.

## Full visual coverage

Audit and renew, where present: repository avatar and social preview; README hero and diagrams; SVG/PNG assets; landing pages; desktop/mobile shells; workbench panels; icons; empty/loading/error/permission/offline states; charts, tables and forms; onboarding and settings; documentation figures; CLI help; release pages and screenshots; examples; localization; motion and accessibility guidance.

## Historical and archival works

Inventory all current and historical artifacts, including archived repositories, branches, tags, releases, old UI concepts, obsolete screenshots and research documents. Classify as **Keep** (preserve provenance), **Reframe** (retain concept with updated explanation), **Replace in active surfaces** (preserve originals in Git history), or **Retire from active navigation** (do not erase historical evidence). Never rewrite Git history or delete useful source material just to make the repository look new.

## Product-specific content rules

Ynifed is a local-first decision and evidence ledger. Keep Decision Records, alternatives, provenance, review signals and the decision graph visually central. Make explicit links to other repositories rather than duplicating their ownership: Reaper owns general language semantics, MEMENTO owns task/memo/alert lifecycle, and Kaskad owns mathematical proof status. Show local-only and export/sync states accurately.

## Implementation contract

- Create repository-specific tokens for color, type, spacing, radius, elevation, motion and focus.
- Produce original vector identity assets and diagrams; do not reproduce reference artwork.
- Map the component inventory to existing implementations.
- Refresh README and public documentation after factual review.
- Update UI surfaces incrementally; keep platform accessibility behavior.
- Add visual regression checks where supported.
- Run available tests/builds and record verification honestly.
- Submit changes through a reviewable branch and PR; do not auto-merge.

## Acceptance checklist

- [ ] Unique logo/mark, hero and social preview.
- [ ] Product-specific tokens and typography spec.
- [ ] Complete screen/component/state inventory.
- [ ] Truthful screenshots of implemented workflows.
- [ ] Documentation/localization review.
- [ ] Keyboard, contrast, scaling and reduced-motion checks.
- [ ] Historical inventory and preservation decisions.
- [ ] Relevant builds and tests pass.
- [ ] Unsupported/conceptual features are labelled.
