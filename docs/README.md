# Documentation index

## Documentation governance

- [Unified documentation standard](UNIFIED_DOCUMENTATION_STANDARD.md) — shared terminology, evidence and consolidation policy.
- [Documentation control](DOCUMENTATION_CONTROL.md) — grammar, ABI, runtime and native-boundary gates.
- [Compression and integrity](DOCUMENTATION_COMPRESSION_STANDARD.md) — lossless documentation editing.


## Shared ecosystem architecture

- [Ivan-VHS ecosystem architecture v1](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_ECOSYSTEM_ARCHITECTURE_V1.md) — shared ownership, module boundaries, versioned contracts, compatibility and CI rules across the eight repositories.

- [Repository-wide documentation and semantics standard](https://github.com/Ivan-VHS/DAK/blob/main/docs/UNIFIED_DOCUMENTATION_STANDARD.md) — maturity, evidence, semantic compaction and publication rules.

## Language and compiler

- [Ynifed-Core language specification v0.1](YNIFED_CORE_SPEC_V0_1.md) — lexical rules, grammar, contracts, types, effects, memory, concurrency, FFI, compiler pipeline and target policy.
- [Proof Engine](PROOF_ENGINE.md) — verification conditions, solver protocol, soundness boundary and trusted computing base.
- [Implementation roadmap](BOOTSTRAP_ROADMAP.md) — stages from the Alpha proof slice to native AOT and self-hosting.

## Database/storage language

- [Ynifed Data Language v0.1](YNIFED_DATA_LANGUAGE_V0_1.md) — .ynq declarations, typed units/currencies, record invariants, bounded PROBE, EXPLAIN, resource limits and non-claims. This is distinct from Reaper-owned NQL and Chronicle storage.

## Native federation language

- [README](../README.md) — product overview, archive adapter, native YNI preview, build and commands.
- [YNI language v1](yni_language_v1.md) — grammar, declarations, effects, resource envelope, commands and compatibility.
- [Native federation architecture](native_federation_architecture.md) — C11 front end, ownership, federation evidence and implementation status.

## Retained decision archive & engineering contracts

- [User guide](user_guide.md) — reproducible decision-archive workflows.
- [Advanced capabilities](advanced_capabilities.md) — lifecycle, covenant, temporal diff, Git candidates, project signals, audit chain, IDE context, EVSP archive and contract boundaries.
- [API reference](api_reference.md) — existing archive host-adapter API.
- [Architecture](architecture.md) — ownership, data flow, persistence and Reaper boundary.
- [Contract-first architecture](contract_architecture.md) — Pact model, preconditions, invariants, effects, resource bounds and evidence levels.
- [Reaper language design](reaper_language_design.md) — source contract integration and parser/runtime limitations.

YNI native checks execute only the declarative language's local parser, validator and graph traversal. The compiler source lives in `src/ynifed_core/`, while the pre-existing archive adapters (`src/ynifed/`), Reaper source contracts, and the YNI front end remain distinct implementation/evidence surfaces. No native Reaper execution, live peer synchronization or 500 MiB archive round-trip is implied.

## Documentation quality

- [Documentation compression and integrity standard](DOCUMENTATION_COMPRESSION_STANDARD.md) — Preserves commands, contracts, limits, warnings, diagnostics, rollback steps and evidence while removing repetition; required for documentation edits.
- [Documentation control](DOCUMENTATION_CONTROL.md) — repository-specific publication and evidence gates.

## Repository structure

- [Repository structure profile](REPOSITORY_STRUCTURE_PROFILE.md) — canonical directory map, ownership boundaries and safe migration rules.
- [Unified repository structure standard](https://github.com/Ivan-VHS/DAK/blob/main/docs/REPOSITORY_STRUCTURE_STANDARD.md) — shared rules for files, branches, history and CI.

## Repository reorganization

- [Repository-specific reorganization plan](REPOSITORY_REORGANIZATION_PLAN.md) — concrete migration priorities, canonical paths, safety boundaries and acceptance checks.
