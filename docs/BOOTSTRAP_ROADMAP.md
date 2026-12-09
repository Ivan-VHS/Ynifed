# Ynifed-Core implementation roadmap

## Stage 0 — Language definition and proof slice

**Goal:** make the Alpha subset executable and make proof claims precise.

- Normative grammar and lexical token table.
- Source spans, AST and deterministic parser.
- Pure scalar functions with contracts.
- Z3 adapter, type-range checks, counterexamples and fail-closed status.
- Positive, negative, malformed and boundary tests.
- Source-hash-bound proof reports.

**Exit gate:** every accepted sample has a complete PROVEN report; any counterexample, unsupported construct or solver uncertainty returns a non-zero compiler result.

## Stage 1 — Semantic core

- Symbol table and two-pass signature/body resolution.
- Structured scalar/refinement type checking.
- Explicit type aliases, user types and module imports.
- Effect inference/closure and call-site marker validation.
- Pure expression semantics and defined arithmetic.
- Quantifier policy and resource-budget enforcement.

**Exit gate:** conformance suite proves valid contracts, rejects mismatches and reproduces deterministic reports.

## Stage 2 — Ownership and control flow

- HIR with control-flow graph and source provenance.
- SSA construction and weakest-precondition/path-condition generation.
- Loop invariants and termination variants.
- Linear/affine resources, borrow checking, state types and regions.
- Channel ownership transfer and protocol verification.

**Exit gate:** no accepted program has an unaccounted ownership transition, use-after-consume, invalid state transition or unproven loop exit.

## Stage 3 — Proof certificates

- Canonical verification-condition serialization.
- Solver evidence and axiom manifests.
- Independent proof checker and cache-key binding.
- Reproducible verification report with resource/timeout limits.

**Exit gate:** proof evidence can be checked independently of the compiler frontend and cannot be reused across changed inputs or targets.

## Stage 4 — Native code generation

- Typed HIR → SSA MIR → target LIR.
- AOT object emission and linker integration.
- System V AMD64, Microsoft x64 and explicitly selected AArch64 ABI profiles.
- Register allocation, calling convention, stack layout and target data layout.
- Optimization passes with proof preservation or regenerated obligations.

**Exit gate:** executable conformance programs pass target tests; object files carry matching source/IR/target evidence; no machine code is emitted after an unproven obligation.

## Stage 5 — Bootstrap and self-hosting

- Minimal C17 Stage 0 compiler.
- Stage 1 compiler written in the accepted Ynifed subset.
- Stage 2 self-hosting build.
- Reproducible Stage 0/1/2 compiler outputs and equivalence checks.

**Exit gate:** independent clean builds reproduce the same compiler artifacts and pass the same conformance suite.

## Stage 6 — Verified OS core

- Target entry and ABI profile.
- Minimal panic/report and platform bridge support.
- Kernel memory/interrupt/device abstractions with explicit capabilities.
- Critical-section invariants and platform-specific proof assumptions.

**Exit gate:** claims are limited to the verified source, target, axioms and hardware profile. No generalized safety certification is inferred from a successful compiler run.


## 2026-12-09 — candidate implementation sync (not yet accepted)

- PR [#40](https://github.com/Ivan-VHS/Ynifed/pull/40) reports `already_signed` from the actual SQLite `INSERT OR IGNORE` row count, so a concurrent writer is not misreported as a new signature.
- The race regression fixture now accepts the keyword arguments supplied to `subprocess.run`, allowing the concurrency path to be exercised without an invalid mock signature.
- **Status:** review-branch candidate. Python package, storage, concurrency and Windows workbench checks must all pass before acceptance. This does not advance compiler bootstrap or verified-kernel stages by itself.
