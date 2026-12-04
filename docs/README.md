# Documentation index

## Product and usage

- [README](../README.md) — product overview, install, fast path and supported commands.
- [User guide](user_guide.md) — reproducible workflows.
- [Advanced capabilities](advanced_capabilities.md) — lifecycle, covenant, temporal diff, Git candidates, project signals, audit chain, IDE context and EVSP archive.

## Engineering contracts

- [Architecture](architecture.md) — ownership, data flow, persistence and Reaper boundary.
- [API reference](api_reference.md) — Python host adapter API.
- [Reaper language design](reaper_language_design.md) — implemented-v1 contract language integration.

The Python package owns the host-side CLI, SQLite, filesystem, Git, GPG and LSP adapters. Reaper .rpr sources carry source-level domain and input-validation contracts with static CI checks; they are not currently parsed or executed by the Reaper runtime. Do not infer a native Reaper backend or ML capability from the presence of a contract file.
