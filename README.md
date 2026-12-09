# Ynifed — engineering decision archive, YNI federation language and contract proofs

<p align="center">
  <img src="assets/ivan-vhs-brand.svg" alt="Ivan-VHS brand identity" width="100%">
</p>

## Ivan-VHS brand standard

This repository follows the canonical Ivan-VHS portfolio identity. Preserve the exact `Ivan-VHS` wordmark and the black, white and yellow visual system in project documentation and first-party assets.



Ynifed is a developer toolset with three distinct components: a Python decision archive for versioned engineering context, a bounded C11 YNI language for read-only repository-relationship graphs, and an alpha Ynifed-Core compiler prototype that checks contracts with an optional SMT solver. The components have separate data models and execution boundaries.

[![CI](https://github.com/Ivan-VHS/Ynifed/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/Ynifed/actions/workflows/ci.yml)
[![Native C11 hardening](https://github.com/Ivan-VHS/Ynifed/actions/workflows/native-c11-hardening.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/Ynifed/actions/workflows/native-c11-hardening.yml)
[![Native C function access](https://github.com/Ivan-VHS/Ynifed/actions/workflows/function-access-c.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/Ynifed/actions/workflows/function-access-c.yml)

## Components at a glance

| Component | Purpose | Main implementation |
|---|---|---|
| Decision Archive | Preserve decisions, context snapshots, alternatives, lifecycle state, temporal relationships and source references | Python package with SQLite persistence and versioned exports |
| YNI v1 | Describe repository identities and typed relationships, validate manifests and trace graph paths | Bounded C11 lexer, parser, validator and read-only graph tracer |
| Ynifed-Core | Parse a supported `.ynf` language slice and check function contracts | Python frontend and Proof Engine with optional Z3 adapter |

The archive is not the compiler runtime. YNI does not fetch repository contents, authenticate to Git hosting, load peer code or mutate remote repositories. The decision archive and its UI-independent data records are not presented as a working desktop application; this repository's current surfaces are CLI, library and native validation tools.

## Architecture

```text
                    Ynifed
                      │
       ┌──────────────┼──────────────┐
       ▼              ▼              ▼
Decision Archive   YNI v1       Ynifed-Core
Python + SQLite    C11 + .yni   Python + .ynf
       │              │              │
context, state,    typed graph,   parse, analyze,
audit, exports     validation     prove contracts
```

## 1. Install the Python package

**Requirements:** Python 3.10 or newer.

```sh
python -m pip install -e .
```

Install the optional proof extra to enable the Z3 adapter:

```sh
python -m pip install -e ".[proof]"
```

The package exposes two console commands:

- `ynifed` — decision archive CLI.
- `ynifedc` — Ynifed-Core contract proof prototype.

## 2. Work with the decision archive

Capture an engineering decision, inspect its project timeline and verify the local audit chain:

```sh
ynifed capture "Use a bounded allocator" --project DAK --emotion uncertainty
ynifed timeline --project DAK
ynifed audit verify
```

The archive records decision context, rationale, alternatives and lifecycle relationships. Its data surfaces include structured JSON and GraphML exports, revision history, EVSP archive serialization and an append-only SHA-256 audit chain. A hash chain provides integrity linkage; it is not itself a digital signature.

## 3. Validate a YNI repository manifest

Build and run the native C11 tests:

```sh
make -C native test
```

The test target validates the checked-in federation example and exercises the native validator. After building, the CLI can also be invoked directly:

```sh
native/build/ynifed-native validate language/examples/ivan-vhs-federation.yni
native/build/ynifed-native trace language/examples/ivan-vhs-federation.yni dak pytyliki 2
```

YNI's `.yni` manifest represents repository identities and typed relationships. The `trace` operation inspects graph reachability with a bounded path depth; it does not inspect source code or perform remote repository operations.

## 4. Check a Ynifed-Core contract module

The compiler prototype accepts a constrained source subset containing module declarations, pure scalar functions, integer/boolean types, `requires`, `ensures`, `old`, straight-line `prove` bodies, typed local bindings, assertions and return statements. Unsupported syntax is rejected instead of being assigned guessed semantics.

```sh
ynifedc prove path/to/module.ynf --target-bits 64 --timeout-ms 5000 --json
```

The proof gate reports each function and obligation:

| Result | Meaning |
|---|---|
| `PROVEN` | The solver established the obligation under the generated assumptions |
| `REFUTED` | The solver found a counterexample |
| `UNKNOWN` | The solver could not establish either outcome, including timeout or unavailable solver |

Only `PROVEN` passes the strict gate. The report binds the result to source hash and proof configuration; it is not an independently checkable proof certificate. A source proof also depends on parser, type checker, verification-condition generation, SMT translation, solver behavior and target layout assumptions.

## Build configuration

| Tool | Minimum or mode | Usage |
|---|---|---|
| Python | 3.10+ | Decision archive and Ynifed-Core |
| Z3 | Optional extra `proof` | SMT-backed contract proof |
| CMake | 3.16+ | Root native C11 targets |
| C compiler | C11 | YNI and native helpers |
| Make | Native test entry point | `make -C native test` |

The root CMake project configures native decision and function-access libraries:

```sh
cmake -S . -B build
cmake --build build --parallel
ctest --test-dir build --output-on-failure
```

## Documentation

- [Ynifed-Core language specification](docs/YNIFED_CORE_SPEC_V0_1.md)
- [Proof Engine](docs/PROOF_ENGINE.md)
- [Compiler bootstrap roadmap](docs/BOOTSTRAP_ROADMAP.md)
- [YNI language v1](docs/yni_language_v1.md)
- [Native federation architecture](docs/native_federation_architecture.md)
- [Decision archive user guide](docs/user_guide.md)
- [Archive API reference](docs/api_reference.md)
- [Architecture and boundaries](docs/architecture.md)
- [Documentation index](docs/README.md)

## Contributing and license

Preserve versioned archive formats, lifecycle semantics, graph validation, YNI syntax and proof behavior when changing the corresponding components. Ynifed is distributed under the [MIT License](LICENSE).

## Sovereign repository operations

See [Sovereign repository operations](.ivhs/README.md) for origin auditing, verified offline Git bundles, guarded internal mirroring, and Forgejo migration procedures.
