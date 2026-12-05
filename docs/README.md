# Documentation index

## Product and usage

- [README](../README.md) — product overview, install, fast path and supported commands.
- [User guide](user_guide.md) — reproducible workflows.
- [Advanced capabilities](advanced_capabilities.md) — lifecycle, covenant, temporal diff, Git candidates, project signals, audit chain, IDE context, EVSP archive and contract boundaries.

## Engineering contracts

- [Architecture](architecture.md) — ownership, data flow, persistence and Reaper boundary.
- [Contract-first architecture](contract_architecture.md) — Pact model, preconditions, invariants, effects, resource bounds and evidence levels.
- [API reference](api_reference.md) — Python host adapter API.
- [Reaper language design](reaper_language_design.md) — implemented-v1 source contract integration and parser/runtime limitations.

The Python package owns the host-side CLI, SQLite, filesystem, Git, GPG and LSP adapters. Reaper .rpr sources carry source-level domain contracts with static CI checks; Python tests execute the host adapter. Reaper sources are not currently parsed or executed by the Reaper runtime. Do not infer a native Reaper backend, a capability sandbox or formal proof from the presence of a contract file.
