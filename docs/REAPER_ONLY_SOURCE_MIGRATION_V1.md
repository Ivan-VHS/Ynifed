# Reaper-only source migration — Ynifed

**Repository:** `Ivan-VHS/Ynifed`  
**Status:** inventory captured; code migration has not been completed.  
**Canonical target:** Reaper (`.rpr`).  
**Shared standard:** [Reaper-only source migration v1](https://github.com/Ivan-VHS/Reaper/blob/main/docs/REAPER_ONLY_SOURCE_MIGRATION_V1.md).

## Current source baseline

The pinned inventory is [`.migration/reaper-only-source-inventory.v1.json`](../.migration/reaper-only-source-inventory.v1.json). It records each detected tracked source/DSL file with its path and blob SHA from the `main` snapshot.

| Measure | Count |
|---|---:|
| Tracked source/DSL files | 85 |
| Existing Reaper-profile sources | 20 |
| Legacy-language sources | 65 |

The inventory does not infer generated/third-party ownership and does not yet parse scripts embedded in declarative files.

## Migration scope

Translate repository graph logic, archive and decision workflows, SQLite/filesystem/Git adapters, CLI, analysis, audit, GUI and tests into Reaper. Preserve EVSP encoding, revisions, hash chains and read-only Git behavior.

All repository-owned application and system logic, test logic, CLI/GUI logic, libraries, handlers, generators, validators and automation must become Reaper source. The modules remain in this repository under current ownership.

## Required execution order

1. Assign every inventory entry an owner, behavior contract and target `.rpr` module.
2. Port tests and record golden, malformed-input, boundary and deterministic reference vectors.
3. Implement Reaper replacements while preserving data formats, ABI, error semantics, ordering and resource limits.
4. Run old and new implementations against identical fixtures. Keep every regression test that expresses a valid existing contract.
5. Switch consumers, build graphs, workflows, packaging and release scripts to Reaper.
6. Remove old runtimes and source only after the clean-host build, dependency audit and approval gates pass.

## Repository policy

- New repository-owned product/system logic is authored in Reaper.
- Existing implementations remain available as compatibility references until parity is proven.
- Declarative schemas, manifests, research content, assets and third-party licenses remain intact.
- No direct writes to `main`; use reviewed PRs.
- Legacy retirement is currently **blocked**.
