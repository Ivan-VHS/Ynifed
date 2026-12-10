# Ynifed — Getting Started

A short guide to the decision archive, YNI graph language, and contract-proof prototype.

## 1. Know the three separate tools

Ynifed contains three independently bounded components:

1. **Decision Archive:** a Python/SQLite archive for versioned engineering decisions.
2. **YNI v1:** a C11 language for repository identities and typed relationships, with validation and bounded graph tracing.
3. **Ynifed-Core:** an alpha compiler/proof prototype for a constrained subset of function contracts.

They do not share one execution model. YNI does not fetch remote repository contents or modify Git hosting. The proof prototype does not claim general-purpose language support.

## 2. Requirements and installation

Python 3.10 or newer:

```sh
python -m pip install -e .
```

Optional SMT solver support:

```sh
python -m pip install -e ".[proof]"
```

## 3. Capture and review a decision

```sh
ynifed capture "Use a bounded allocator" --project Duck --emotion uncertainty
ynifed timeline --project Duck
ynifed audit verify
```

The archive supports revision history, structured exports, and an append-only SHA-256 audit chain. The chain links record integrity; it is not a digital signature.

## 4. Validate a YNI graph manifest

Build and test the native component:

```sh
make -C native test
```

After the native binary has been built, validate and trace the example manifest:

```sh
native/build/ynifed-native validate language/examples/ivan-vhs-federation.yni
native/build/ynifed-native trace language/examples/ivan-vhs-federation.yni duck pytyliki 2
```

The trace follows declared graph relationships up to the supplied depth. It does not inspect source code in the named repositories.

## 5. Try the proof prototype

```sh
ynifedc prove path/to/module.ynf --target-bits 64 --timeout-ms 5000 --json
```

The alpha prototype accepts a limited subset: module declarations, pure scalar functions, integer/boolean types, `requires`, `ensures`, `old`, straight-line proof bodies, typed local bindings, assertions, and returns.

Interpret results carefully:
- `PROVEN`: the solver established the obligation under generated assumptions.
- `REFUTED`: a counterexample was found.
- `UNKNOWN`: neither result was established, for example due to timeout or missing solver.

Only `PROVEN` passes the strict gate. The report is not an independently checkable proof certificate.

## 6. Build native contracts

```sh
cmake -S . -B build
cmake --build build --parallel
ctest --test-dir build --output-on-failure
```

See [Decision Archive Guide](docs/user_guide.md), [YNI language v1](docs/yni_language_v1.md), [Proof Engine](docs/PROOF_ENGINE.md), and [Architecture](docs/architecture.md).

## First contribution checklist

Keep archive schemas, lifecycle transitions, YNI grammar, and proof semantics stable. Add regression tests and explicitly label unsupported language constructs rather than assigning them guessed behavior.
