# YNIFED — Yield-Native Interface for Formal Execution & Design

**Ynifed-Core 0.1.0-Alpha**  
**Paradigm:** Contract-First · Proof-Carrying Code · Zero-Trust  
**Target direction:** Native AOT, bare-metal and YnifedOS kernel

Ynifed is an independent systems language built around explicit truth conditions. A function is not accepted because it appears plausible: its preconditions, state transitions, effects, arithmetic safety and postconditions must be proven against the language semantics and declared assumptions.

> If it is not proven, it is not emitted.

## What exists now

The first executable compiler slice includes:
- a lexer with source spans and explicit operator tokens;
- a predictive parser for modules and pure scalar functions;
- an AST for contracts, expressions and straight-line proof bodies;
- a Z3-backed Proof Engine for `requires`, `ensures`, `old`, `assert`, scalar bounds and arithmetic safety;
- counterexample reports and a strict fail-closed compilation gate.

Install and run:

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e ".[proof]"
ynifedc prove examples/safe_increment.ynf
```

The CLI exits successfully only when every function in the input module is proven.

## Example

```ynifed
module arithmetic {
    fn safe_increment(value: u8) -> u8 pure
    requires value < 255;
    ensures result == old(value) + 1;
    {
        prove {
            return value + 1;
        }
    }
}
```

The prover checks the input range, the precondition, checked arithmetic, return range and postcondition. Removing the precondition exposes a counterexample at the maximum `u8` value.

## Architecture

```text
.ynf source
   │
   ▼
Lexer ──► Predictive Parser ──► AST
                                  │
                                  ▼
                          Contract Checker
                                  │
                                  ▼
                             Proof Engine
                            (SMT / Z3)
                                  │
                         PROVEN only gate
                                  │
                                  ▼
                         HIR → MIR → LIR
                                  │
                                  ▼
                       x86_64 / AArch64 AOT
```

The lower native pipeline is the target architecture, not a shipped feature yet. See [the proof engine design](docs/PROOF_ENGINE.md) and [implementation roadmap](docs/BOOTSTRAP_ROADMAP.md).

## Language guarantees and limitations

Ynifed uses checked fixed-width arithmetic in its current specification: operations must prove that results remain in the declared type range. Unknown solver results, timeouts, unsupported syntax and unsupported effects block the proof gate.

A successful SMT check proves only the encoded obligations under the exact semantics, solver, axioms and target assumptions. It does not independently prove the solver, compiler, linker, foreign code, hardware or every possible property of a program. The current report is source-hash-bound evidence, not yet an independently checkable proof certificate.

There is no mandatory VM, JIT or garbage collector in the target design. Bare-metal targets may still need minimal entry, ABI, stack and panic-report support.

## Existing decision archive

The repository's earlier Python decision-history and archive functionality is retained as a compatibility subsystem under `src/ynifed/`. It is not the Ynifed language runtime or compiler. Its SQLite schema, WAL behavior, EVSP archives and audit records are kept separate from Ynifed-Core.

## Build and verification

```bash
python -m pip install -e ".[proof]"
scripts/build.sh
```

The build runs the Python package tests, compiler lexer/parser/proof tests, CLI smoke checks and the sample proof. It does not claim native code generation, self-hosting or kernel execution.

## Documentation

- [Language specification v0.1](docs/YNIFED_CORE_SPEC_V0_1.md)
- [Proof Engine](docs/PROOF_ENGINE.md)
- [Implementation roadmap](docs/BOOTSTRAP_ROADMAP.md)
- [API reference](docs/api_reference.md)
- [User guide](docs/user_guide.md)

License: MIT.
