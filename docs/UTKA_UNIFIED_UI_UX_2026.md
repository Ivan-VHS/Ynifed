# UTKA Unified UI/UX 2026 — Ynifed Workbench

**Product:** Ynifed Workbench  
**Purpose:** Engineering decision archive, federation language and contract-proof tools.  
**Status:** canonical design contract and product UX inventory; this file is not proof that every listed surface is implemented.  
**Scope:** desktop, responsive, documentation and supported host surfaces in this repository.

## 1. Unified direction

Use the shared dark/ivory/gold shell and common interaction grammar; distinguish decision records, YNI manifests, .ynq queries and proof-compiler output with explicit surface labels.

All products share one interaction grammar: clear task-first hierarchy, visible state, predictable navigation, honest progress, progressive disclosure, reusable components, keyboard access, high-DPI behavior and restrained motion. The shared language is modern technical editorial design: precise grids, quiet surfaces, sharp typographic hierarchy, fine borders, purposeful density and one focused accent rather than decorative noise.

The same component rules apply portfolio-wide, but the product is not forced into the same screen layout. An editor remains an editor, an evidence inspector remains read-only, a mathematical reader remains editorial, an audio workstation remains a production surface, and KUNGEN remains a learning system.

## 2. Source consolidation and precedence

The following earlier work has been reviewed and consolidated into this contract. Existing source documents remain available for detailed requirements and historical traceability:

- docs/EDITORIAL_SHELL_UX_STANDARD_V1.md
- README.md (component ownership and local-first Workbench boundaries)
- design-system/typography-v1.json
- shared IVHS visual and motion standards

**Precedence when sources disagree:**
1. Product semantics, data contracts, safety/privacy boundaries and actual implementation evidence.
2. The existing 40026 interaction/accessibility requirements and this unified component contract.
3. Shared semantic tokens: IVHS Triad 22 and UTS-30 where already adopted.
4. Product-owned brand and data-visualization semantics.
5. Optional material/atmosphere profiles such as Imperial Noir, Mora Amber, Editorial Shell and other visual references.

The older visual documents are profiles or detailed adapters, not permission to create competing button, navigation, spacing, focus or motion rules. Their useful patterns are retained; incompatible decorative palettes are not stacked together. Existing code and tests remain the source of truth for implementation status.

## 3. Shared visual foundation

- **Palette:** use the repository's canonical semantic token source. In the UTKA technical shell, use the IVHS Triad 22 black/white/yellow system. Product-owned semantic accents (for example Kaskad research identity and KUNGEN brand identity) remain intact where explicitly defined.
- **Typography:** follow UTS-30. Default interface face: Inter; technical/editorial controls: IBM Plex Sans; code and IDs: JetBrains Mono / IBM Plex Mono; long research reading may use Literata or PT Serif. Decorative/script families are restricted to short identity artwork, never controls or body text.
- **Geometry:** 4 px base scale; preferred spacing steps 4, 8, 12, 16, 24, 32 and 48 px. Use 8 px as the common layout rhythm.
- **Targets:** 40–44 logical px for frequent desktop actions; 44 px minimum where practical for touch controls and 48 dp for touch-first surfaces. Dense data rows may be smaller only when still legible and operable.
- **Surfaces:** stable opaque panels for source code, logs, measurements, formulas, waveforms, evidence and tables. Translucency is optional shell chrome only and always has an opaque fallback.
- **Composition:** one primary task surface, one contextual inspector, and secondary navigation/tools that can collapse. Remove zones that do not serve this product.

### Semantic roles

Use named roles rather than scattered literal values: `page`, `surface`, `raised`, `text`, `secondary`, `muted`, `border`, `brand`, `onBrand`, `focus`, `selection`, `success`, `warning`, `error` and `info`. Status always has text/icon/shape alongside colour. Yellow is a focused brand/action signal, not long-form body text. Text on yellow is dark ink.

## 4. Shared interaction grammar

- Persistent context: product identity, current workspace/object, scoped search or command entry and genuine session state.
- Primary work surface: owns the largest area and keeps the next useful action obvious.
- Context inspector: selected-object facts, provenance, units, status and help.
- Action row: a small set of contextual actions next to the object they affect.
- Filter/view strip: visible scope and selected filter; preserve query during navigation.
- Dialog: clear title, concise consequence, primary and cancel actions, safe Escape behavior and focus restoration.
- Feedback: acknowledge a local action immediately; announce completion only after the operation has actually completed.
- Empty/loading/stale/partial/failed/success states are distinct; no simulated backend state, telemetry or completion.
- Destructive or irreversible actions state scope and consequence, and provide undo/recovery where the data model supports it.

## 5. Accessibility, motion and performance

- Meet WCAG 2.2 AA contrast targets: 4.5:1 normal text and 3:1 large text and essential non-text control boundaries; aim higher for sustained reading.
- Full keyboard operation, visible focus distinct from hover/selection, meaningful accessible names, label/control associations and logical focus restoration are required.
- Test 100%, 125%, 150% and 200% scaling, narrow windows, localization expansion and keyboard-only workflows.
- Respect high contrast, text scaling and OS reduced-motion preferences. Colour, motion and hover are never the only state cue.
- Motion budgets: acknowledgement 0–40 ms; hover/focus 80–140 ms; pane transition 160–240 ms; context transition 260–380 ms. Reduced Motion removes spatial movement and caps retained fades at 80 ms.
- Eco mode suppresses nonessential refresh, particles, blur and ambient effects. No perpetual animation, flashing or decorative parallax in precision workflows.
- Presentation code never enters DSP, benchmark, driver inspection, kernel, compiler, queue-policy, proof-validation or other domain-critical worker paths.
- Do not recolour measured values, audio waveforms, spectral plots, syntax meaning, mathematical proof status or security severity as brand decoration.

## 6. Product UX inventory — 50 surfaces and interaction patterns

This is the product-specific design backlog and acceptance map. Each item is a UX contract to implement or verify against the real product; it is not a claim of current runtime availability.

| # | Surface / pattern | UX contract |
|---:|---|---|
| 01 | **Workbench dashboard** | Show decision counts and recent activity from the local archive only, with a timestamped source. |
| 02 | **Decision list** | Filter decisions by status, owner, date and project while preserving exact record identity. |
| 03 | **Decision detail** | Separate context, alternatives, rationale, consequences and source references. |
| 04 | **Decision composer** | Capture a decision with required fields and inline validation before saving. |
| 05 | **Alternative comparison** | Compare options on criteria with explicit weights and missing-data markers. |
| 06 | **Chronological archive** | Navigate the SQLite-backed decision history in time order. |
| 07 | **Revision timeline** | Show each revision and its author/time where available; make no server-sync claim. |
| 08 | **Optimistic conflict dialog** | Explain stale version conflicts and let the user compare before retrying. |
| 09 | **Local persistence status** | Show local data path and last successful write without implying remote backup. |
| 10 | **Decision export** | Preview schema and selected records before exporting. |
| 11 | **YNI manifest editor** | Edit federation manifests with syntax-aware fields and clear required/optional markers. |
| 12 | **Manifest outline** | Navigate declarations, providers, capabilities and dependencies. |
| 13 | **Manifest validator** | Show line/field diagnostics and preserve exact source positions. |
| 14 | **Federation graph** | Visualize declared relationships, not imagined runtime connectivity. |
| 15 | **Provider registry view** | Show configured provider identity, capability and current validation state. |
| 16 | **Capability detail** | Explain each declared capability and the execution boundary it implies. |
| 17 | **.ynq query editor** | Edit Ynifed Data Language source with clear file type and syntax highlighting. |
| 18 | **Query schema browser** | Browse tables/fields from the selected schema snapshot. |
| 19 | **Query plan preview** | Display the supported parsed plan and its inputs before execution. |
| 20 | **Query results grid** | Show typed columns, nulls, units and bounded result counts. |
| 21 | **Query error inspector** | Identify parser, schema, execution and permission errors separately. |
| 22 | **Compiler workspace** | Separate source, diagnostics and compiled artifact status. |
| 23 | **Proof compiler input map** | Show source inputs and declared contract dependencies. |
| 24 | **Contract browser** | Navigate typed contracts, invariants and validation rules. |
| 25 | **Precondition view** | Show required inputs and their validation outcomes before compilation. |
| 26 | **Postcondition view** | Display asserted outputs and whether evidence exists for each. |
| 27 | **Invariant inspector** | Explain invariant failures with exact fields and source references. |
| 28 | **Compilation progress** | Show real compiler stage and progress where available; otherwise use indeterminate feedback. |
| 29 | **Compiler diagnostics** | Use stable IDs and exact source locations with copyable evidence. |
| 30 | **Artifact provenance** | Bind outputs to source revision, compiler version, flags and timestamp. |
| 31 | **Cross-language adapter matrix** | Show each adapter's implementation and test evidence separately. |
| 32 | **Contract parity report** | Compare canonical contract cases across adapters without claiming parity from compilation alone. |
| 33 | **Test explorer** | List actual contract tests, suites and the last verified result. |
| 34 | **Test diff and failure detail** | Show expected/actual values and preserve the failing case. |
| 35 | **Search all workspaces** | Scope search across decision records, manifests and query files explicitly. |
| 36 | **Command palette** | Expose common archive, editor, validation and export commands. |
| 37 | **Contextual inspector** | Show selected record or declaration metadata without covering the primary work surface. |
| 38 | **Navigation history** | Return to previous record, source location or query state. |
| 39 | **Theme and density settings** | Persist presentation preferences independently of source or decision data. |
| 40 | **Keyboard shortcuts** | Support predictable navigation and editor actions with collision-free bindings. |
| 41 | **Accessible form labels** | Associate labels, validation messages and units with all fields. |
| 42 | **High-DPI and zoom** | Maintain data readability at 200% and across window sizes. |
| 43 | **Reduced motion** | Remove spatial transitions and keep compile/validation timing independent. |
| 44 | **Empty and partial states** | Explain when the archive, provider list, schema or test index is empty or unavailable. |
| 45 | **Privacy and local-first notice** | Show local storage and any external provider boundary before data leaves the host. |
| 46 | **Import preview** | Validate imported records and duplicates before merging into the archive. |
| 47 | **Backup and restore** | Preview snapshot age and data scope before restore; protect against stale overwrite. |
| 48 | **History recovery** | Restore a prior decision or workspace snapshot with explicit conflict handling. |
| 49 | **Help and terminology** | Link language, contract and archive concepts to the canonical glossary. |
| 50 | **Status and maturity labels** | Distinguish implemented, validation-only, planned and unsupported behavior. |

## 7. Product architecture boundary

The shared design system owns presentation tokens, layout, navigation, interaction states, accessibility and motion. Product code owns domain state, validation, execution, data provenance, permissions and persistence. Theme changes must never alter application behavior or protocol meaning.

Where a feature needs a native compositor, device provider, background service, remote API, audio engine, compiler or privileged broker, the UI must show a maturity label and must not imply that the missing backend exists. Keep labels such as **Implemented**, **UI preview**, **Backend**, **Policy only**, **Native gate**, **Planned** and **Unsupported** explicit and evidence-backed.

## 8. Definition of Done

A UI/UX change is ready only when:
- The component uses semantic tokens and the shared spacing/type scale.
- Normal, hover, pressed, selected, disabled, focus, error and warning states are defined.
- Keyboard-only and screen-reader names are checked.
- Text and control contrast meet the stated thresholds in every supported theme.
- 200% scale, narrow layout and localization are reviewed.
- Reduced Motion and Eco paths preserve all state information.
- Loading, empty, partial, stale and failure states are truthful.
- Domain data, deterministic behavior, execution semantics and permissions are unchanged.
- Automated tests and manual platform smoke checks are recorded separately.
- The actual implementation status is updated; a design document alone does not mark a feature complete.

## 9. Maintenance

This file is the repository's single entry point for the 2026 unified UI/UX contract and its 50-pattern product inventory. Preserve linked detailed source documents; update this file when their reusable patterns are adopted or superseded. Do not add another competing palette or component canon without updating the shared source and validating all affected adapters.
