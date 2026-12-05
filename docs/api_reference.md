# API reference

This page describes the retained Python decision archive API. It is not the public API of the Ynifed-Core language or Proof Engine.

## Storage

The package exposes `Storage` from `ynifed.storage`, immutable domain records from `ynifed.domain`, EVSP serialization from `ynifed.archive`, LSP transport from `ynifed.lsp` and deterministic archive analysis from `ynifed.insights`.

- `Storage(path)`: open or initialize a database.
- `capture_snapshot(...)`: create a decision snapshot and its first revision.
- `load_snapshot(snapshot_id)`: return Snapshot or None.
- `add_branch(...)`: store a rejected alternative and its reason.
- `add_relation(...)`: validate and persist a temporal relation.
- `evolve(...)`: atomically add a content revision with optimistic version checking.
- `set_lifecycle_status(...)`: validate and persist a state transition.
- `bind_context(...)`: bind a repository-relative file range.
- `seal_snapshot(...)`, `verify_audit_chain()`: maintain and verify the archive audit chain.
- `export_json(...)`, `export_graphml(...)`: serialize a decision graph.
- `backup(destination)`: create a consistent online backup.

Use Storage as a context manager so the SQLite connection is closed deterministically.

## EVSP

- `encode_evs(snapshot)`: deterministic EVSP v1 bytes.
- `decode_evs(data)`: validate and decode an archive.
- `write_evs(snapshot, destination)`: atomically write one archive.
- `read_evs(source)`: read and validate an archive.

CRC32 detects accidental corruption; it is not authentication.

## Ynifed-Core compiler

The compiler package is `ynifed_core`. The supported command is:

```bash
ynifedc prove examples/safe_increment.ynf
```

Its current Alpha API surface is intentionally limited to lexical analysis, parsing and scalar pure-function proof. Native code generation is not yet implemented.
