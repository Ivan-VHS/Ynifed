# Ynifed Function Access Audit v1

**Scope:** Decision Context Archive CLI, SQLite adapter, temporal analysis, audit, EVSP archive and IDE context integration.

## Current access model

Ynifed remains a CLI-first tool; there is no complete native desktop GUI. A bounded C11 domain core now exists under `native/decision/`: snapshot creation/evolution, branch records, six relation types, temporal validation, acyclic `extends/depends_on` graph checks and lifecycle transition events. It is an in-memory reference slice, not the full persistent Ynifed application. Its existing command families include:

| Function | Current entry point |
|---|---|
| Capture, branch, relate, evolve | `ynifed capture/branch/relate/evolve` |
| Lifecycle status | `ynifed status` |
| Timeline, show, export | `ynifed timeline/show/export` |
| Temporal and covenant analysis | `ynifed logic-diff`, `ynifed covenant-check` |
| Read-only Git inventory | `ynifed ghost-branches` |
| Project signals and architecture risk | `ynifed signals`, `ynifed risk` |
| IDE context and LSP | `ynifed context-bind/context-at/ide-server` |
| Audit chain and signatures | `ynifed audit seal/sign/verify/verify-signatures` |
| Binary archive and backup | `ynifed archive`, `ynifed backup` |

The Mora integration currently defines a panel-only workbench contract; it is not a finished desktop GUI or a marketplace editor extension. IDE integration provides an LSP hover primitive, not a complete extension package.

## Required access reconciliation

1. Keep CLI commands as the authoritative route until a real C GUI adapter ships. The new C domain API does not yet replace the SQLite/EVSP/GPG host adapters.
2. Add a versioned command manifest containing command ID, description, arguments, output type, maturity and safe host effects.
3. Generate `ynifed --help`, documentation and any future Mora panel from the same command manifest.
4. The eventual Mora panel should expose timeline, snapshots, alternatives, temporal relations, source context, diffs, covenant checks, project signals and audit evidence.
5. State-changing commands must require explicit confirmation and preserve revision/history. Git branch inventory stays read-only.
6. Mark the Reaper Pact source contracts as source-level/unevaluated where the current Reaper parser/runtime has not verified their execution.

## Acceptance

- Every supported CLI command is discoverable through command help and documentation.
- Unsupported or absent GUI routes are labelled `CLI only` rather than shown as working buttons. Native C domain operations are labelled partial until persistence, audit and export adapters are ported.
- Read-only Git operations, SQLite writes, GPG signing and filesystem writes have distinct effect labels.
- No risk score is displayed as calibrated probability or human/team health diagnosis.
