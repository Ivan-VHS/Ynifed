# Ynifed architecture

## Product boundaries

Ynifed has two deliberately separated subsystems:

1. **Ynifed-Core** — the independent language frontend, semantic analysis, Proof Engine, intermediate representations and future native AOT backends.
2. **Decision Archive compatibility subsystem** — the retained Python package for decision snapshots, temporal history, SQLite persistence, audit records and reproducible exports.

The archive package is not the language runtime and does not participate in the compiler's proof semantics.

## Compiler pipeline

1. Source input `.ynf` is tokenized by the single-pass lexer with source spans.
2. The predictive parser builds an immutable AST and rejects malformed or unsupported grammar.
3. Semantic analysis resolves names and types, enforces preconditions, effects and ownership rules, and lowers contracts to verification conditions.
4. The Proof Engine proves every required obligation. A counterexample or an unknown result blocks further compilation.
5. A future lowering pipeline converts typed HIR to SSA MIR and target-specific LIR.
6. A future AOT backend emits object code for a declared target ABI only after proof and lowering gates pass.

## Current implementation slice

The current compiler supports module declarations, pure scalar functions, integer/boolean types, `requires`, `ensures`, `old`, straight-line `prove` bodies, typed local bindings, assertions, return statements and a bounded expression grammar.

The Z3 adapter uses mathematical integers together with explicit fixed-width range obligations. This makes arithmetic overflow an explicit proof failure rather than implicit wraparound. The target pointer width and solver timeout are included in the proof configuration.

The current source parser is intentionally smaller than the complete language specification. Unsupported features are rejected; the implementation does not synthesize missing semantics.

## Proof gate

For every obligation, the engine checks whether the assumptions and negated goal are satisfiable:

- UNSAT → `PROVEN`;
- SAT → `REFUTED` with a counterexample;
- UNKNOWN/timeout/unavailable solver → `UNKNOWN`.

Only `PROVEN` is accepted by the strict gate. A structured report binds the result to source SHA-256, compiler version, solver version, target pointer width and timeout. This report is not yet an independently checkable proof certificate.

## Trust boundary

A source-level proof is conditional on parser/type-checker correctness, verification-condition generation, the SMT translation, solver behavior, imported axioms and target data layout. It does not independently prove the compiler, linker, foreign implementation, firmware or physical hardware.

The target design has no mandatory VM, JIT or garbage collector. A bare-metal target may still require minimal startup, stack, ABI and panic/report support. Such code is target support rather than a managed language runtime.

## Decision archive boundary

The retained `src/ynifed/` package continues to own:
- SQLite connection and transactions;
- WAL, backups and schema migrations;
- snapshot, revision, branch and temporal relation records;
- EVSP v1 archive serialization;
- SHA-256 audit chain and optional GPG signatures;
- historical context lookup and deterministic reports.

The archive retains its compatibility guarantees and identifiers. Its records may document compiler decisions, assumptions and proof report hashes, but the archive schema is not the compiler IR or a source of proof axioms.

## Verification

`scripts/build.sh` runs Python compilation, repository tests, both CLI smoke checks and the sample proof. It does not claim native backend emission, bootstrap compilation, self-hosting or kernel execution.

See [the language specification](YNIFED_CORE_SPEC_V0_1.md), [Proof Engine](PROOF_ENGINE.md) and [implementation roadmap](BOOTSTRAP_ROADMAP.md).
