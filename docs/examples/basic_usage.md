# Basic Ynifed workflow

Create the initial decision record and include explicit acceptance criteria where useful:

    ynifed capture "Keep the DAK boot parser deterministic" --project DAK --emotion uncertainty --metadata required_concepts='["deterministic","bounded memory"]'

Preserve an alternative and explain why it was rejected:

    ynifed branch --id <snapshot_id> --content "Dynamic parser registry" --reason "Exceeds the boot-stage memory budget"

Capture the follow-up decision and relate it to the previous record:

    ynifed capture "Defer dynamic extension loading until runtime initialization" --project DAK --emotion confidence
    ynifed relate <new_snapshot_id> <previous_snapshot_id> extends --note "The follow-up retains deterministic boot behavior"

Inspect history and export a portable graph:

    ynifed timeline --project DAK --format tree
    ynifed export --format json --output decisions.json
    ynifed export --format graphml --output decisions.graphml
    ynifed export --format svg --output decisions.svg
    ynifed export --format html --output decisions.html

The JSON fixture at tests/fixtures/sample_graph.json demonstrates the interchange schema.
