# Documentation index

## Product and usage

- [README](../README.md) — product overview, archive adapter, native YNI preview, build and commands.
- [User guide](user_guide.md) — reproducible decision-archive workflows.
- [Advanced capabilities](advanced_capabilities.md) — lifecycle, covenant, temporal diff, Git candidates, project signals, audit chain, IDE context, EVSP archive and contract boundaries.

## Native federation language

- [YNI language v1](yni_language_v1.md) — grammar, declarations, effects, resource envelope, commands and compatibility.
- [Native federation architecture](native_federation_architecture.md) — C11 front end, ownership, federation evidence and implementation status.

## Engineering contracts

- [Architecture](architecture.md) — ownership, data flow, persistence and Reaper boundary.
- [Contract-first architecture](contract_architecture.md) — Pact model, preconditions, invariants, effects, resource bounds and evidence levels.
- [API reference](api_reference.md) — existing archive host-adapter API.
- [Reaper language design](reaper_language_design.md) — source contract integration and parser/runtime limitations.

YNI native checks execute only the declarative language's local parser, validator and graph traversal. The pre-existing archive adapters, Reaper source contracts and the YNI front end remain distinct implementation/evidence surfaces. No native Reaper execution, live peer synchronization or 500 MiB archive round-trip is implied.
