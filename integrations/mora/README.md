# Ynifed — Mora workbench integration

**Status:** specified, not activated  
**Surface:** local decision-context panel  
**Contract:** [workbench.v1.json](workbench.v1.json)

Mora provides a compact workspace for exploring Ynifed decision snapshots, lifecycle history, alternatives, temporal relationships, source bindings and audit evidence. Ynifed owns all decision semantics and persistence; Mora presents them without creating a second source of truth.

## Workspace views

The planned panel contains a decision timeline, snapshot detail, alternative comparison, relationship navigation, source-context links and an audit-integrity view. Status and risk summaries must remain traceable to the underlying records and their evidence.

## Safety and data integrity

- No implicit capture or lifecycle transition is permitted.
- Every mutation must be a deliberate user action routed through a validated Ynifed operation.
- Audit records are append-only. Mora must not rewrite or truncate the audit chain.
- Git ghost-branch inventory remains read-only; no ref cleanup or branch changes are performed by the panel.
- No remote synchronization, hidden polling, or command execution is introduced.
- No executable entry point is declared. This is a panel contract, not a native launcher.
- When activated, the surface must use native Mora host-panel widgets only; browser and WebView renderers are out of scope. Until then, the panel remains specified, not implemented.

## Shell behavior

The panel inherits the shared `MORA_THEME_MODE` semantic tokens and supports reduced motion and responsive reflow. It remains local-first and preserves explicit empty, unavailable, invalid and integrity-failure states.

## Canonical project routes

- [Ynifed README](../../README.md)
- [Documentation index](../../docs/README.md)
- [Architecture](../../docs/architecture.md)
- [Contract-first architecture](../../docs/contract_architecture.md)
- [Advanced capabilities](../../docs/advanced_capabilities.md)

The current implementation and its documented host-adapter boundaries remain authoritative. A future Mora UI must not imply a native Reaper runtime, formal proof or remote service that the project has not verified.
## Visual reference

The future native panel uses the shared Imperial Noir tonal system: #070707 foundation, #111315 work surfaces, #FFFFFF primary text, #A6A6A6 supporting text and #FFD400 for primary actions/focus. C/G tonic is the stable shell role; Eb/Bb minor-third content is secondary; G/D perfect-fifth actions receive the gold accent. Lifecycle and audit meaning remain explicit in text and icons; colour alone is never the status. This is a design target, not a claim that a panel has been implemented or validated.

## Mora window profile

See [window-profile.v1.json](window-profile.v1.json). Ynifed is an embedded decision-context panel with a timeline as its main surface and snapshot, alternatives, temporal relations and audit evidence in the context area. Hiding the panel preserves the selected snapshot. Every mutation remains an explicit call to a validated Ynifed operation; audit history remains append-only and Git ghost-branch inspection remains read-only. The profile remains **specified, not activated**.
