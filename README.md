# Ynifed

> **Product system:** [PRODUCT_SYSTEM.md](PRODUCT_SYSTEM.md)

**Главный центр приложения:** [Control Center](control-center/) · [Карта системы](CONTROL_CENTER.md).


![Ynifed unified UI/UX hero](docs/uiux/hero.svg)

**Unified UI/UX 2026:** shared components, accessibility and motion contract; [50-pattern product UX specification](docs/UTKA_UNIFIED_UI_UX_2026.md) (design inventory, not an implementation-status claim).


![Ivan-VHS](assets/ivan-vhs-brand.svg)

**Engineering decision archive, YNI federation language, Ynifed Data Language and contract-proof compiler prototype.**

Ynifed brings together independently bounded components: the legacy Python decision archive, the C11 YNI federation-manifest language, the database-only Ynifed Data Language (.ynq) alpha, the Reaper-owned Nexus application/query layer and the Ynifed-Core proof compiler. These surfaces have separate owners and execution boundaries.

[![CI](https://github.com/Ivan-VHS/Ynifed/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/Ynifed/actions/workflows/ci.yml)
[![Native C11 hardening](https://github.com/Ivan-VHS/Ynifed/actions/workflows/native-c11-hardening.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/Ynifed/actions/workflows/native-c11-hardening.yml)
[![Native function access](https://github.com/Ivan-VHS/Ynifed/actions/workflows/function-access-c.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/Ynifed/actions/workflows/function-access-c.yml)

## Desktop application

[**Download Ynifed Workbench — Windows x64**](https://github.com/Ivan-VHS/Ynifed/releases)

The desktop app captures decisions, displays the chronological SQLite archive, opens revision history and saves edits with optimistic version checks. Data stays in the local application-data directory; this release does not synchronize to a server. Version tags (v*) attach Ynifed-Workbench-windows-x64.zip to the GitHub Release.

Run from source with `python desktop/ynifed_desktop.py`.


## Components

| Component | Purpose | Implementation |
|---|---|---|
| Decision Archive | Store decisions, alternatives, context, lifecycle and source references | Python package with SQLite persistence and versioned exports |
| YNI v1 | Describe repository identities and typed relationships; validate and trace bounded graphs | C11 lexer, parser, validator and read-only tracer |
| Ynifed Data Language | Declare typed storage entities, keys, relationships, invariants and bounded data queries | C11 .ynq v0.1 compatibility parser plus v0.2 VAULT profile, contract verifier and in-memory evaluator |
| Ynifed Nexus | Catalogue, provider/consumer contracts and application-level NQL plans | Reaper .rpr; keep app/domain/query-plan ownership here |
| Ynifed-Core | Parse a supported .ynf subset and check function contracts | Python frontend and proof engine; optional Z3 adapter |

These components do not share an execution model. The archive is not a compiler runtime. YNI does not fetch repository contents, authenticate with Git hosting, load peer code or mutate remote repositories. .ynq is a storage-language alpha, not the Reaper-owned NQL plan language and not a durable database engine.


## Ynifed Data Language v0.2

Ynifed's database-only `.ynq` language now has an additive `VAULT / WEAVE / FACET / GRAIN` profile with typed values, key and relation contracts, index declarations, invariant checks, bounded `SEEK` queries, transaction-contract declarations and access-policy metadata. The original `DATABASE / ENTITY / FIELD / RECORD / PROBE` v0.1 source profile remains supported.

~~~sh
make -C native test
native/build/ynifed-db validate database/examples/commerce.ynq
native/build/ynifed-db run database/examples/commerce.ynq
~~~

The v0.2 evaluator remains bounded and in-memory. Foreign-key and uniqueness contracts are checked, but `BEACON` declarations do not build physical indexes; `OATH` validates an ACID/isolation contract but does not commit durable transactions; roles are metadata, not an authorization service. There is no WAL/MVCC engine, replication transport, SQL wire protocol or graph/event/analytics runtime in this release.

See [Ynifed Data Language v0.2](docs/YNIFED_DATA_LANGUAGE_V0_2.md) for the grammar, implemented subset, limits and staged roadmap.

## Install

**Requirements:** Python 3.10 or newer.

~~~sh
python -m pip install -e .
~~~

Install the optional SMT proof dependency:

~~~sh
python -m pip install -e ".[proof]"
~~~

The package provides two console commands:

- ynifed — decision archive CLI.
- ynifedc — Ynifed-Core proof prototype.

## Use the decision archive

Capture a decision, inspect its project timeline and verify the local audit chain:

~~~sh
ynifed capture "Use a bounded allocator" --project DAK --emotion uncertainty
ynifed timeline --project DAK
ynifed audit verify
~~~

The archive supports structured exports, revision history, EVSP serialization and an append-only SHA-256 audit chain. The chain links record integrity; it is not a digital signature.

## Validate a YNI manifest

Build and run the native C11 tests:

~~~sh
make -C native test
~~~

After the native binary has been built, validate and trace the checked-in federation manifest:

~~~sh
native/build/ynifed-native validate language/examples/ivan-vhs-federation.yni
native/build/ynifed-native trace language/examples/ivan-vhs-federation.yni dak pytyliki 2
~~~

YNI traces declared graph relationships with a bounded path depth. It does not inspect repository source code or perform remote repository operations.

## Query typed data with Ynifed Data Language

The database-only .ynq profile declares entities, typed fields, units/currencies, invariants, complete records and PROBE predicates. It rejects invalid records and mismatched units before query execution. EXPLAIN reports the source record, schema version, matched predicates and invariants checked at ingestion.

~~~sh
make -C native test
native/build/ynifed-db validate database/examples/portfolio.ynq
native/build/ynifed-db run database/examples/portfolio.ynq
~~~

This alpha evaluates bounded, source-loaded records in memory. It is separate from Reaper NQL and does not provide a durable Chronicle backend, WAL, MVCC, distributed transactions, snapshots, subscriptions, query-cost guarantees or privacy budgets.

## Check a Ynifed-Core module

~~~sh
ynifedc prove path/to/module.ynf --target-bits 64 --timeout-ms 5000 --json
~~~

The alpha prototype accepts a constrained source subset: module declarations, pure scalar functions, integer and boolean types, requires, ensures, old, straight-line proof bodies, typed local bindings, assertions and returns. Unsupported syntax is rejected rather than assigned guessed semantics.

| Result | Meaning |
|---|---|
| PROVEN | The solver established the obligation under generated assumptions |
| REFUTED | The solver found a counterexample |
| UNKNOWN | Neither outcome was established, including timeout or unavailable solver |

Only PROVEN passes the strict gate. The report binds the result to source hash and proof configuration; it is not an independently checkable proof certificate.

## Native build

The root CMake project configures native contract libraries:

~~~sh
cmake -S . -B build
cmake --build build --parallel
ctest --test-dir build --output-on-failure
~~~

The primary YNI test entry point remains make -C native test.

## Architecture and documentation

- [Ynifed-Core specification](docs/YNIFED_CORE_SPEC_V0_1.md)
- [Proof Engine](docs/PROOF_ENGINE.md)
- [Compiler bootstrap roadmap](docs/BOOTSTRAP_ROADMAP.md)
- [YNI language v1](docs/yni_language_v1.md)
- [Ynifed Data Language v0.2](docs/YNIFED_DATA_LANGUAGE_V0_2.md)
- [Ynifed Data Language v0.1 compatibility profile](docs/YNIFED_DATA_LANGUAGE_V0_1.md)
- [Native federation architecture](docs/native_federation_architecture.md)
- [Decision archive guide](docs/user_guide.md)
- [Archive API reference](docs/api_reference.md)
- [Architecture and boundaries](docs/architecture.md)
- [Documentation index](docs/README.md)
- [Unified documentation standard](docs/UNIFIED_DOCUMENTATION_STANDARD.md)
- [Documentation control](docs/DOCUMENTATION_CONTROL.md)

Ynifed is distributed under the [MIT License](LICENSE). Preserve archive formats, lifecycle semantics, graph validation, YNI grammar and proof behavior when changing the corresponding components.

## Shared visual system

This repository follows the [IVHS Triad 22 color system](design-system/IVHS_COLOR_SYSTEM_V1.md). Validate the canonical 22-color token contract with `python design-system/validate_palette.py`.


## Ivan-VHS brand standard

This repository follows the [Ivan-VHS brand standard](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_BRAND_STANDARD_V1.md) for the parent publisher lockup. The product identity, scope and technical maturity remain primary.


## New contributor resources

- [Getting started](GETTING_STARTED.md) — build, run, and verify the first supported workflow.
- [FAQ](FAQ.md) — answers to common beginner questions and project boundaries.


## Reaper-only Ynifed Nexus foundation

The new Nexus application logic is being built in Reaper `.rpr` modules. The first reviewable slice adds a stable catalogue entity model, normalized read-only manifest validation, dependency graph checks, provider/consumer contract compatibility rules and a bounded NQL plan evaluator.

- [Nexus vision and five-subsystem architecture](docs/YNIFED_NEXUS_VISION_V1.md)
- [Reaper-only implementation decision](docs/decisions/0001-reaper-only-nexus.md)
- [Stage 1 implementation report and limitations](docs/YNIFED_NEXUS_STAGE1_REPORT.md)

Run the Reaper CLI catalogue preview with the pinned Reaper toolchain installed:

```sh
python -m reaper apps/nexus/ynifed_nexus.rpr
```

The pinned-Reaper workflow checks and executes the regression fixture and CLI preview through the reference interpreter and bytecode VM. This increment does **not** yet provide automatic directory/GitHub discovery, a new durable Reaper database, a SQL/PostgreSQL adapter or Covenant Studio. The existing Python SQLite/archive and C11 YNI code remain compatibility components; they are not described as Reaper ports. The separate .ynq v0.2 database-language alpha adds typed schemas, key and relation contracts, invariant checks and bounded in-memory queries; it does not implement Nexus business logic, NQL or durable storage.
