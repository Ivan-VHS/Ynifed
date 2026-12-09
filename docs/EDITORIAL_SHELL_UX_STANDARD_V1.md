# Editorial Shell UX Standard v1

**Scope:** graphical application shells and their responsive surfaces across the Ivan-VHS ecosystem.  
**Reference:** the user-supplied portrait mobile media-detail screen, interpreted as a structural and material reference only. Product branding, logos, content, and exact screen composition are not copied.

## 1. Shared interaction grammar

Use the following reusable composition where it supports the actual task:

1. **Persistent context bar:** application identity, current workspace, global search/command entry, notifications or operation queue when implemented, and account/session context when available.
2. **Primary work surface:** the main task owns the largest area. It may be an editor, device inventory, sample-generation workspace, research article, or desktop canvas—not automatically a media player.
3. **Context cards:** compact cards hold provenance, selected-item details, status, help, and secondary metadata. Keep critical task content out of decorative cards.
4. **Action row:** a small set of labelled, task-specific actions placed close to the object they affect. Icon-only actions require accessible names and tooltips.
5. **Filter and view strip:** horizontal chips or tabs switch real categories, scopes, or views. Selected state must be visible without relying on colour alone.
6. **Optional floating preview:** use only when it preserves continuity with a real open item or operation. It must be dismissible, movable where appropriate, and must not cover primary controls.
7. **Responsive reflow:** wide screens may use three zones; medium screens collapse the inspector or navigation; narrow screens use one primary column and a drawer, bottom bar, or sheet. Do not shrink text or hit targets to imitate a desktop screenshot.

The composition is a vocabulary, not a mandatory template. Remove any region that does not serve the product.

## 2. Visual foundation

The portfolio's optional **Imperial Noir & Glass** material layer takes its cues from the supplied reference: near-black architectural framing, crisp warm-white information, two restrained charcoal surface levels, thin graphite/metal edges and a single local Signal Gold highlight. It is a reusable surface language, not a mandate to recolour every product or copy a video-player screen.

Shared material anchors:
- Workspace: `#050505`
- Shell: `#070707`
- Primary panel: `#111315`
- Elevated panel: `#1A1C20`
- Main text: `#F5F5F5`
- Supporting text: `#D8DADF`
- Muted metadata: `#979BA4`
- Structural edge: `#34373D`
- Active-plane / focus gold: `#FFD700`
- Gold hover: `#FFE36A`
- Selection tint: `#332A00`

These anchors are additive. Each product retains its established identity and domain semantics: Reaper's own language accents, Pytyliki's read-only diagnostic signals, OPlague's critical red, Ventu's creative audio identity, Kaskad's jade research code, and the DAK shell's strict black/white/yellow rules remain authoritative within their domains. The parent Ivan-VHS wordmark keeps its own approved signature colours; product-shell gold is not a replacement for a product's logo palette.

Glass is a material for transient shell chrome, a persistent context bar, compact non-critical cards and inspectors. Keep dense or precision content opaque: source code, logs, diagnostics, hashes, measurements, formulas, waveforms, mixer meters, package evidence and project data. Limit nesting to two translucent planes. Provide a solid fallback when native backdrop blur is absent; text, focus rings and hit targets must remain crisp.

Mora Amber, walnut, linen, jade, cobalt and other existing product materials remain available where they are already part of a brand identity. Combine them through surface roles and accents rather than blending every product into one palette.

Reference-derived composition:
1. A compact context bar identifies the current product/workspace and exposes only real global actions.
2. One primary work surface owns the largest visual area.
3. Metadata and labelled actions sit close to the selected object.
4. Related objects appear as compact, readable rows/cards only when they exist in the product model.
5. Progress indicators show an actual time, task, byte or lifecycle value. Never add decorative progress, fake view counts, ratings, downloads or activity.
6. A bottom navigation bar is appropriate for touch-first flows only; desktop navigation remains in the product's established rail/dock pattern.

The media-player reference is adapted by domain. It may inform a real media preview; for a developer tool it becomes editor/context hierarchy; for research it becomes a reading column and evidence inspector; for an attention workspace it becomes a typed record board. Do not copy unrelated controls, thumbnails or promotional metadata.

## 3. Interaction and accessibility contract

- Maintain an 8 px rhythm with a 4 px base scale; use consistent spacing, alignment, and restrained radii.
- Keep frequent controls at least 44 logical px high; use 48 dp for touch-first Android surfaces.
- Provide a visible keyboard focus ring of at least 2 px. Focus must be distinct from hover and selection.
- Meet WCAG AA contrast: 4.5:1 for normal text and 3:1 for large text.
- Support keyboard, pointer, and touch paths for primary actions. Provide visible labels for important actions.
- Respect reduced motion, text scaling, high contrast, DPI changes, and localization. Motion acknowledges an action; it must not become ambient decoration.
- Every destructive operation needs explicit scope, confirmation when appropriate, and an undo or recovery story consistent with the product's data model.
- Empty, loading, stale, unavailable, partial, failed, and successful states must be distinct. Never imply a backend action from a local-only toggle.
- Do not invent telemetry, previews, test success, hardware capability, synchronization, or completion state. Show provenance and timestamps where applicable.

## 4. Product adapters

| Repository | Interface direction | Preserve |
|---|---|---|
| DAK | Mora desktop/shell: persistent context bar, application workspace, quick controls, app-specific content panels, and contextual preview only for a real open task | DAK's 65/25/10 black-white-yellow identity, Mora surface language, and all UI/BACKEND/POLICY/GATE boundaries |
| Reaper | Native language workbench: compact command bar, activity rail, editor-first workspace, collapsible inspector, diagnostics/output strip, and project context | Source editor priority, canonical language-service behaviour, capability-gated commands, real compiler/debugger status, and existing shortcuts |
| Pytyliki | Processor workstation: device/CPU overview, measurement and test views, read-only data tables, compact filter strip, and report/export actions | Native C11 Win32 surface, read-only measurement semantics, white/blue/red functional meaning, DPI/accessibility rules, and no fabricated telemetry |
| OPlague | Device/driver workbench: inventory-first workspace, explicit read-only status, bus/category filters, item details, evidence and export actions | Read-only boundary, actual detected inventory, disabled privileged actions, and truthful unsupported/unavailable states |
| VentuSample | Audio-workshop layout: generation controls, real sample preview where available, parameter groups, preset actions, output/history panel, and export status | Existing audio-generation model, sample/preset semantics, local-first export boundary, and separation of audio-only modules into this repository |
| Kaskad | Editorial research reader: calm sticky navigation, reading column, section index/filter chips, formula/evidence panels, and source links | Static semantic HTML/CSS architecture; research documents remain authoritative; no UI rewrite of definitions, proofs, numbers, or epistemic status |
| Ynifed | Existing local-first Tk desktop workbench for decision capture, project timeline, revision history and rejected alternatives; the separate Windows-only Function Access window is a C11 registry utility | Preserve local SQLite storage, optimistic-version checks, append-only audit continuity and lifecycle rules; do not turn the archive UI into a YNI editor or remote Git client |
| MEMENTO | RIFT attention workspace when hosted: responsive sticker board, tag/status/priority filters, detail sheet, history and undo-first actions | Existing typed/versioned sticker contracts, deterministic projections, bounded history, stale-safe undo/redo, and explicit local/outbox boundaries |

### Ynifed desktop boundary

The installed desktop workbench is a local SQLite archive UI implemented with the repository's existing Tk compatibility host. It captures and inspects decision snapshots; it is not a native YNI editor, compiler UI, remote repository browser or synchronization client. The separate C11/Win32 Function Access tool is Windows-only and must continue to expose only registry actions accepted by `fa_registry_action_available`. Do not add a GUI framework or expand archive authority as part of shell styling.

## 5. Implementation boundaries

The UI is a presentation and interaction layer. It must dispatch through each repository's existing public contracts and capability checks; it must not duplicate domain state or bypass the native service boundary.

A screenshot or mockup is not proof of implementation. Mark preview-only, planned, partial, delegated, and unavailable capabilities accurately. Capture screenshots from the running application before claiming a visual feature is shipped. Do not add a frontend framework, remote font dependency, telemetry service, or background polling loop merely to achieve visual parity.

## 6. Acceptance checklist

- [ ] The primary product task remains visually dominant.
- [ ] Top bar, action row, filters, and context cards appear only where they improve the workflow.
- [ ] Wide, medium, narrow, 200% zoom, and high-DPI layouts reflow without losing state or clipping actions.
- [ ] Keyboard focus, touch targets, labels, contrast, and reduced-motion behaviour pass review.
- [ ] Opaque data surfaces remain legible; optional materials have opaque fallbacks.
- [ ] Every status and metric has a real source or is explicitly marked unavailable/unmeasured.
- [ ] No product branding, domain semantics, APIs, data contracts, or authority boundaries are silently changed.
- [ ] Visual regression evidence comes from the running product, not a concept image.
