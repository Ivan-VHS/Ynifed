# YNIFED LANGUAGE SPECIFICATION

**Language:** YNIFED — Yield-Native Interface for Formal Execution & Design  
**Profile:** Ynifed-Core 0.1.0-Alpha  
**Paradigm:** Contract-First · Proof-Carrying Code · Zero-Trust  
**Intended targets:** x86_64 and AArch64 bare-metal, kernels and safety-critical systems

## 1. Normative status

This document defines the intended language architecture and the subset implemented by the first compiler vertical slice. A feature marked *specified* is not necessarily implemented. Compiler reports must identify the exact source hash, target assumptions, solver and obligations examined.

The initial executable slice supports:
- source spans, lexical tokens and a predictive parser;
- module/function signatures and scalar integer/boolean types;
- pure functions with explicit `requires`, `ensures` and a `prove` body;
- `let`, `assert`, `return`, `old(...)` and arithmetic/logical expressions;
- SMT-backed proof obligations for preconditions, assertions, integer bounds, division safety, return bounds and postconditions.

The following remain specified but are not yet compiler features: structs, enums, state machines, refinement declarations, generic types, quantifiers, loop invariants, ownership/regions, channels, FFI wrapper generation, HIR/MIR/LIR and native code generation.

## 2. Design principles

1. **Proof before emission.** A native artifact may be emitted only when every required obligation is proven for the declared target and assumptions.
2. **Fail closed.** Solver `UNKNOWN`, timeout, unsupported syntax, unsupported effects or an incomplete proof report is not success.
3. **Explicit contracts.** Functions state their preconditions, postconditions, effects and resource/ownership requirements.
4. **No ambient authority.** Access to I/O, memory regions, interrupts, network and foreign code crosses explicit capability/effect boundaries.
5. **Deterministic compilation.** Source, target triple, compiler build, solver configuration, axioms and proof results are bound into build evidence.
6. **No hidden undefined behavior.** Arithmetic, pointer validity, ownership, aliasing and state transitions must be defined by the language or rejected.
7. **Small trusted base.** Solver integration, proof checker, target ABI lowering, linker/runtime stubs and imported axioms are explicit trust roots.

## 3. Lexical structure

### 3.1. Token families

**Structural:** `{ } [ ] ( ) ; , : :: . .. -> ->> ~>`  
**Contractual:** `pact requires ensures invariant effect pure prove old assert`  
**Operational:** `module import type let fn struct enum match loop for while return`  
**Logical/arithmetic:** `true false ! && || => == != < <= > >= + - * / %`

Identifiers are case-sensitive. Integer literals accept decimal and hexadecimal notation. Line comments begin with `//`. Source positions are one-based line/column pairs and byte/character offset in the decoded source.

### 3.2. Operators

- `::` is the effect marker. An effectful operation must be visibly marked at the call site.
- `->>` is the data-flow pipe. Its left result becomes the first argument of the next call.
- `~>` consumes a linear resource or closes its ownership obligation.
- `=>` is logical implication in contract expressions.
- `old(x)` refers to the value at function entry, not the current value.

### 3.3. Explicit statement termination

Every statement and contract clause ends with `;`. A newline never inserts a terminator. The parser rejects missing terminators and ambiguous token sequences.

## 4. Core grammar (Alpha subset)

The following EBNF describes the implemented parser slice, not the full future language:

```ebnf
module       = "module", identifier, "{", { function }, "}" ;
function     = "fn", identifier, "(", [ parameters ], ")", "->", type,
               [ "pure" | "effect", identifier ],
               { requires | ensures },
               "{", "prove", "{", { statement }, "}", "}" ;
parameters   = parameter, { ",", parameter } ;
parameter    = identifier, ":", type ;
requires     = "requires", expression, ";" ;
ensures      = "ensures", expression, ";" ;
statement    = let_statement | assert_statement | return_statement ;
let_statement= "let", identifier, ":", type, "=", expression, ";" ;
assert_statement = "assert", expression, ";" ;
return_statement = "return", expression, ";" ;
type         = identifier ;
expression   = literal | identifier | "old", "(", identifier, ")"
             | "!", expression | "-", expression
             | "(", expression, ")"
             | expression, binary_operator, expression ;
```

The initial body is straight-line: a single final return is required. Control flow, member expressions, loops, pattern matching, generic type constructors and user-defined records are reserved for later profiles.

## 5. Function and contract semantics

A function is a state transformer:

`f : (x : T) -> U`

with precondition `P(x)` and postcondition `Q(x, result, old(x))`.

For all values in the declared input types, the compiler checks:

`TypeBounds(x) ∧ P(x) ∧ BodySemantics(x) ⇒ Q(x, result, old(x))`

A function's preconditions define its valid call domain. The compiler proves the postcondition for every input satisfying those preconditions; it does not claim correctness for callers that violate them. Preconditions must also be mutually satisfiable. Contradictory preconditions are rejected to prevent vacuous proofs.

### 5.1. Contract obligations

- Input values satisfy their declared type ranges.
- Each precondition is well-defined and has type `bool`.
- Each assertion follows from the established path conditions.
- Each local initializer satisfies its declared type.
- Arithmetic operations do not overflow or underflow their fixed-width type.
- Division and remainder have a non-zero divisor.
- The return expression satisfies the function return type.
- Every postcondition follows from the preconditions and body semantics.

### 5.2. Function effects

A function marked `pure` has no observable effects. Effectful functions declare an effect set, for example `effect IO`. An effectful call must be marked `::`, and effects propagate to the caller. The compiler rejects an undeclared or unhandled effect.

The initial Proof Engine accepts pure scalar functions only. It returns `UNKNOWN` for effectful functions; such a function cannot pass the proof gate in this profile.

## 6. Type system

### 6.1. Scalar types

The initial proof profile defines `bool`, `u8/u16/u32/u64/u128`, `i8/i16/i32/i64/i128`, `usize/isize` and mathematical `int`.

Fixed-width integer operations have checked semantics. The prover models values as mathematical integers and generates a range obligation after each arithmetic operation. The operation is valid only if its mathematical result remains in the declared range. Silent wraparound is not implicit; a future standard library may introduce explicitly named wrapping or saturating operations.

`usize` and `isize` depend on the selected target pointer width. The prototype defaults to 64 bits and exposes the width as a verifier setting.

### 6.2. Refinement types

A refinement type is a base type restricted by a predicate:

`T_refined = { x ∈ T_base | P(x) }`

At construction and external module boundaries, the predicate must be proven or checked by an explicit boundary guard. Once established, the refinement becomes an assumption available to downstream proofs. A refinement is not trusted solely because a value has been cast or named.

### 6.3. State and linear types

The intended type system encodes resource states, such as `File@Open` and `File@Closed`, in the type. A state-changing operation consumes the old state and returns the new state. Linear values must be consumed exactly once; use-after-consume, double-close, duplication or escape beyond a region is a compile-time error.

These features are specified for the next ownership/type-system milestone and are not claimed by the initial scalar verifier.

## 7. Memory and concurrency model

### 7.1. Memory ledger

The language has no implicit garbage collector and no unrestricted manual free. Allocation is an explicit request to a named region or allocator under a size/alignment/lifetime contract. A region is reclaimed when its scope ends only after the compiler proves that no reference escapes and no live borrow remains.

The ledger records allocation provenance, region ownership, size, alignment, lifetime and reclamation obligations. The ledger is a compile-time ownership model; it does not imply that hardware memory is physically preallocated.

### 7.2. Ownership and borrowing

Every mutable object has one exclusive owner. Shared reads require a verified immutable borrow. Mutable borrows are exclusive and cannot overlap incompatible access. Raw pointers are confined to explicitly unsafe/foreign boundaries with documented invariants.

### 7.3. Concurrency

Threads communicate through typed channels. Sending transfers ownership or performs a permitted copy of a `Copy` message. The sender loses access to a moved message. Shared mutable memory is not part of the default concurrency model.

The channel protocol, cancellation, bounded capacity, backpressure and shutdown semantics must be specified before a concurrent program can claim race freedom.

## 8. Foreign-function interface

C/C++ interoperability uses explicit foreign declarations and generated sandbox wrappers. The wrapper validates input refinements, resource lengths, alignment and ownership before entry, and validates output invariants on return.

A wrapper cannot mathematically prove arbitrary foreign implementation behavior from a declaration alone. The foreign function is a trusted boundary unless independently verified or constrained by a separately checked implementation. Such a boundary must appear in the proof report and effect manifest.

## 9. Proof Engine architecture

The Proof Engine constructs verification conditions from the typed intermediate representation. Its primary judgement is:

`Γ, P ⊢ Body : Q`

For a straight-line body, the verifier derives symbolic expressions and safety obligations. Later control-flow profiles use weakest-precondition or SSA/path-condition generation.

The SMT interface reports exactly three semantic outcomes:

- `PROVEN`: the negation of the obligation is unsatisfiable.
- `REFUTED`: a satisfying model is a counterexample.
- `UNKNOWN`: timeout, unsupported theory, solver uncertainty or unavailable solver.

Only `PROVEN` satisfies the compilation gate. A human-readable report is not yet a portable, independently checkable proof certificate. Certificate serialization and a small proof checker are required before the project claims full proof-carrying binaries.

## 10. Compiler pipeline

1. **Lexer / Parser:** deterministic tokenization, source spans and AST construction.
2. **Contract Checker:** name/type resolution, effect checks, refinement checks and verification-condition generation.
3. **Proof Engine:** SMT solving, counterexample extraction, proof-status aggregation and certificate production.
4. **Code Generation:** HIR → MIR → LIR, target ABI lowering, register allocation, instruction selection and object emission.

Code generation is gated by complete proof evidence. An optimization pass must preserve the proof assumptions and semantics; otherwise the affected obligations must be regenerated and discharged.

### 10.1. Intermediate representations

- **HIR:** typed expressions, contracts, effects, ownership and source provenance.
- **MIR:** explicit control flow, SSA values, checked arithmetic and proof obligations.
- **LIR:** target-sized values, register/stack assignments, alignment, calling convention and machine-level effect calls.

No IR level may silently discard a safety property needed by a later stage.

## 11. Native targets and ABI

The initial target roadmap is x86_64 and AArch64. ABI profiles must be versioned, including argument/return classification, stack alignment, callee/caller-saved registers, unwind policy and target data layout.

- System V AMD64 ABI for supported Unix-like targets.
- Microsoft x64 ABI for supported Windows targets.
- AArch64 platform ABI profiles must identify the exact platform and PCS variant.

SIMD features (AVX/AVX-512, NEON/SVE) require explicit target-feature declarations and runtime deployment compatibility. A compiler must not emit an instruction set that the target contract does not permit.

## 12. Runtime boundary

Ynifed has no mandatory VM, JIT or garbage collector. AOT machine code executes directly on the target CPU. Minimal startup, ABI shims, stack setup, panic reporting or platform entry code may still be needed for a particular target; these are target support components, not a managed language runtime.

Debug builds may include assertion/contract monitors. Production builds may remove checks only when the corresponding obligations are proven and the removal preserves observable semantics.

## 13. Bootstrap and self-hosting

- **Stage 0:** a C17 bootstrap compiler parses a restricted grammar and emits a trusted bootstrap representation.
- **Stage 1:** a compiler written in the Stage 0 subset implements the full type/contract pipeline.
- **Stage 2:** the compiler becomes self-hosting and produces reproducible builds of itself.
- **Stage 3:** critical kernel modules are compiled with the verified toolchain and target-specific ABI evidence.

A stage is complete only with source, build instructions, reproducibility evidence and cross-stage equivalence tests. A bootstrap plan is not evidence of a working self-hosting compiler.

## 14. Standard library trust tiers

- **Core:** integer/boolean types, checked arithmetic, slices, basic memory abstractions and proof primitives.
- **System:** explicit I/O, files, network and device access with effect declarations and capability boundaries.
- **Platform:** OS-specific services, entry points, interrupt and kernel APIs bound to a target ABI.

Each public library operation has a normative signature, pre/postconditions, effects, ownership rules and resource limits.

## 15. Toolchain

- `ynifedc`: compiler and proof gate.
- `ynifed-lsp`: contract/type/effect aware language server.
- `ynifed-prove`: verification-condition and proof-report tooling.
- `ynifed-doc`: documentation generation from signatures and contracts.
- Conformance corpus: positive, negative, malformed-input, counterexample, boundary and deterministic-replay programs.

## 16. Maturity and trust statement

Ynifed-Core 0.1.0-Alpha is a language specification plus an initial lexer/parser/SMT proof slice. It is not yet a native compiler, verified runtime, self-hosting toolchain or production-ready safety certification. No source-level proof should be described as proof of physical hardware, solver implementation, foreign code, firmware or target ABI correctness.
