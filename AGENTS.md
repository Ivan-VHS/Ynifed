# Ynifed repository engineering agreement

## Product identity

Ynifed-Core is an independent contract-first systems programming language and AOT compiler project. Its canonical language specification is `docs/YNIFED_CORE_SPEC_V0_1.md`. The proof and verification policy is defined in `docs/PROOF_ENGINE.md`.

The repository also retains the earlier decision archive and its Python host-I/O compatibility package under `src/ynifed/`. That package is a separate compatibility subsystem, not the Ynifed language runtime.

## Ownership and boundaries

- Ynifed owns its grammar, lexer, parser, AST, semantic analysis, type/effect system, proof engine, IR, code generation and language toolchain.
- Target-specific native operations must use explicit, versioned ABI and platform contracts. Hardware access, privileged operations, MMIO, DMA and firmware mutation are not implicit compiler capabilities.
- The language has no mandatory VM, JIT or garbage collector. Do not claim a complete native backend, bootstrap compiler or self-hosting implementation until target execution evidence exists.
- Imported axioms, SMT solver assumptions, foreign code and target ABI are trust boundaries. Record them explicitly.
- The retained archive subsystem owns its existing SQLite, filesystem, Git, WAL, EVSP and audit compatibility behavior. Do not mix its data schema with compiler IR or proof artifacts.

## Proof and safety invariants

- `PROVEN` is the only result accepted by strict compilation.
- `REFUTED`, `UNKNOWN`, solver timeout, missing solver, unsupported syntax and incomplete reports must fail closed.
- Every proof report is bound to the exact source hash and target/solver configuration.
- Do not describe a solver result as an absolute proof of the compiler, solver, foreign code, hardware or unmodeled properties.
- Fixed-width arithmetic must not silently wrap. Overflow, division by zero, invalid pointer use, ownership and state transitions require explicit semantics and proof obligations.
- Linear resources must have explicit creation, transfer, consumption and region-exit behavior before code generation is enabled.
- Untrusted FFI is never assumed correct solely from a declaration or wrapper signature.

## Engineering workflow

- Perform an audit-first inventory before broad changes: repository tree, entry points, build configuration, dependencies, tests, docs, public API and compatibility surfaces.
- Define normative API signatures, types, ownership rules, effects, lifecycle transitions and failure modes before implementing cross-module features.
- Keep source grammar, AST, semantic rules, IR and backend contracts aligned; add positive, negative, malformed-input, boundary and deterministic replay tests.
- Preserve existing archive identifiers, SQLite schema, WAL/backup behavior, EVSP format and audit-chain continuity unless a separately versioned migration is justified.
- Record exact verification commands and results. A lexer test is not parser proof; a source test is not runtime proof; a solver report is not a native backend test.
- Keep changes scoped, reviewable and reversible. Do not add a language feature by documenting it alone.

## Current acceptance baseline

The Alpha compiler slice is limited to pure scalar straight-line functions with explicit contracts. Native code emission must remain disabled until semantic checking, proof evidence and target lowering have their own acceptance gates.
