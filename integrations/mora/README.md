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

## Shell behavior

The panel inherits the shared `MORA_THEME_MODE` semantic tokens and supports reduced motion and responsive reflow. It remains local-first and preserves explicit empty, unavailable, invalid and integrity-failure states.

## Canonical project routes

- [Ynifed README](../../README.md)
- [Documentation index](../../docs/README.md)
- [Architecture](../../docs/architecture.md)
- [Contract-first architecture](../../docs/contract_architecture.md)
- [Advanced capabilities](../../docs/advanced_capabilities.md)

The current implementation and its documented host-adapter boundaries remain authoritative. A future Mora UI must not imply a native Reaper runtime, formal proof or remote service that the project has not verified.
