# Ynifed Decision Archive — compatibility guide

This guide covers the retained decision archive CLI. It is separate from Ynifed-Core source compilation.

## Database

Commands use SQLite. By default the database is `./ynifed.db`. Pass `--db` or set `YNIFED_DB`. Existing schema migrations v1–v3 and snapshot data remain compatible.

## Create a decision snapshot

    ynifed capture "Use a bounded allocator" --project DAK --emotion breakthrough

Allowed markers: focus, frustration, breakthrough, uncertainty, confidence, confusion and satisfaction. The `--emotion` option can be repeated. New snapshots start in lifecycle state `proposed`.

## Rejected alternative

    ynifed branch --id <snapshot_id> --content "Binary tree" --reason "Too complex for the boot stage"

A rejection reason is mandatory and cannot be empty.

## Relationships

    ynifed relate <source_id> <target_id> extends --note "Next iteration"

Supported types: extends, depends_on, contradicts, inspired_by, replaces and parallel. For extends/depends_on, the target must be no newer than the source, and the combined graph must remain acyclic.

## Lifecycle and revisions

    ynifed status <snapshot_id> active --reason "Work started"
    ynifed status <snapshot_id> accepted --reason "Review completed"
    ynifed evolve <snapshot_id> "Refined allocator design" --expected-version 1 --emotion confidence
    ynifed show <snapshot_id>

Each lifecycle change records a reason and timestamp. Content evolution increments the version atomically and retains prior revisions. `--expected-version` rejects stale writes.

## Source context bindings

    ynifed context-bind <snapshot_id> src/kernel/allocator.ynf 40 88
    ynifed context-at src/kernel/allocator.ynf 52

The archive stores repository-relative ranges and resolves them through its existing LSP endpoint. This is decision-context navigation; the compiler's parser and type checker are implemented independently in `ynifed_core`.

## Audit and archive

    ynifed audit seal <snapshot_id>
    ynifed audit seal-all --project DAK
    ynifed audit verify
    ynifed audit sign <snapshot_id> --key-id maintainer@example.org
    ynifed audit verify-signatures
    ynifed archive <snapshot_id> --output decision.evs

SHA-256 records and optional local GPG signatures preserve archive integrity. They do not create an external trusted timestamp or legal certification. EVSP v1 uses CRC32 for accidental-corruption detection, not author authentication.

## Export and backup

    ynifed timeline --project DAK --format list
    ynifed export --format json --output graph.json
    ynifed export --format graphml --output graph.graphml
    ynifed backup --output backups/ynifed.db

For more detail, see [architecture](architecture.md), [API reference](api_reference.md) and [archive capabilities](advanced_capabilities.md).
