# Documentation index

## Language and compiler

- [Ynifed-Core language specification v0.1](YNIFED_CORE_SPEC_V0_1.md) — lexical rules, grammar, contracts, types, effects, memory, concurrency, FFI, compiler pipeline and target policy.
- [Proof Engine](PROOF_ENGINE.md) — verification conditions, solver protocol, soundness boundary and trusted computing base.
- [Implementation roadmap](BOOTSTRAP_ROADMAP.md) — stages from the Alpha proof slice to native AOT and self-hosting.

## Retained decision archive

- [Decision archive guide](user_guide.md) — snapshots, relations, lifecycle, context bindings, audit and exports.
- [Advanced archive capabilities](advanced_capabilities.md) — archive, audit, backup, context and report boundaries.
- [Archive API reference](api_reference.md) — retained Python compatibility package.

## Engineering

- [Architecture](architecture.md) — compiler/application boundaries and data flow.
- [Contract architecture](contract_architecture.md) — formal contracts and proof evidence policy.

The compiler source lives in `src/ynifed_core/`. The retained decision archive lives in `src/ynifed/`; it is not the language runtime. The Alpha compiler currently proves only the documented pure scalar subset. Native code generation, self-hosting and kernel execution are roadmap items.
