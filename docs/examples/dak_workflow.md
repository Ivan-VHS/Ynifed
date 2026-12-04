# DAK engineering decision workflow

This example uses DAK as the project context.

1. Capture a decision before implementation, not after the fact.
2. Add all serious alternatives as branches with concise rejection reasons.
3. Capture a new snapshot when the chosen approach changes; connect it with extends, replaces, contradicts, or another supported relation.
4. Set lifecycle metadata to accepted, superseded, or abandoned when the decision is resolved.
5. Bind an implementation snapshot to its Git commit after the commit exists.
6. Export an HTML/SVG timeline for design review and keep the JSON archive with project documentation.
7. Use health and risk reports as aggregate, non-diagnostic engineering signals only.

Example:

    ynifed capture "Persist symbol indexes with bounded memory" --project DAK --emotion focus
    ynifed status <snapshot_id> accepted
    ynifed git-bind <snapshot_id> --repo . --commit HEAD
    ynifed ghosts --repo . --inactive-days 90
    ynifed health --project DAK
    ynifed risk <snapshot_id>

Ghost-branch inspection is read-only. It never deletes local or remote branches automatically.
