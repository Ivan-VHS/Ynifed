# VHS-IR v2 adoption — Ynifed

**Role:** YNI/YNF context, policy, decision records and durable snapshots.  
**Current status:** language/profile surfaces exist; only explicitly executable language subsets may lower to VHS-IR.

## Canonical contract

All executable cross-language modules target **VHS-IR v2**. Reaper owns its semantic contract; the machine schema is [v2 IR schema](https://github.com/Ivan-VHS/Reaper/blob/main/language-fabric/v2/ir.schema.json), and the normative design is [VHS-IR v2 — Unified Executable IR](https://github.com/Ivan-VHS/Reaper/blob/main/docs/VHS_IR_V2_UNIFIED_EXECUTION.md). The shared opcode and repository/language registries are maintained in the Reaper repository under `language-fabric/v2/`.

A repository adapter must preserve the source language's observable behavior, source-byte spans, type identity, evaluation order, errors, ownership/lifetime, effects, ABI and resource limits. An adapter is not complete because a parser accepts a file or because a source-language name appears in a manifest.

## Required adapter lifecycle

1. Identify the exact language, version, dialect, compiler/toolchain and source digest.
2. Parse using the language's authoritative frontend and retain UTF-8 byte source maps.
3. Build a typed semantic model; preserve the source language's runtime profile.
4. Lower only supported constructs into registered VHS-IR v2 operations.
5. Run structural, CFG/dominance, type, effects, ownership, exception, concurrency and target-ABI verification.
6. Execute through a qualified VHS VM or backend and compare against the authoritative language runtime.
7. Publish conformance evidence and the exact implemented feature matrix.

Unverified constructs must fail closed or stay outside the executable module. They must not be silently replaced with a similar-looking operation.

## Existing implementation anchors

- `language/` — YNI/YNF language examples and profile material.
- `src/` and `native/` — native and host integration surfaces.
- `examples/`, `tests/` and `.realization/` — reproducible examples and decision context.

## Ynifed responsibilities

- Classify every construct as executable logic, declarative policy, immutable evidence or persisted snapshot data.
- Lower only executable, typed, side-effect-declared constructs to VHS-IR v2.
- Keep snapshots, decision records, provenance and context bundles as signed/hashed data artifacts, not executable instructions.
- Route policy evaluation through explicit, versioned inputs and return explainable decisions with source references.
- Expose host filesystem, process, clock or network operations only through explicit capability-gated adapter calls.

## Acceptance gates

Require deterministic policy fixtures, stable decision/source identifiers, malformed-input rejection, snapshot integrity checks, no ambient host I/O and differential tests against the authoritative YNI/YNF semantics. A snapshot's presence must never be interpreted as an instruction to execute it.
