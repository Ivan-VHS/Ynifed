# Ynifed-Core Proof Engine

## 1. Objective

The Proof Engine is the compilation gate between semantic analysis and native emission. Its job is not to guess intent or repair a program. It constructs verification conditions and returns a soundly bounded result: `PROVEN`, `REFUTED` or `UNKNOWN`.

Only `PROVEN` is accepted by strict compilation. Both counterexamples and uncertainty stop the pipeline.

## 2. Function judgement

A function with input state `x`, precondition `P`, body `B` and postcondition `Q` is accepted only when:

`TypeBounds(x) ∧ P(x) ∧ Defined(B, x) ∧ Semantics(B, x) ⇒ Q(x, B(x), old(x))`

Additionally, `P` must be satisfiable. This blocks vacuous contracts such as `requires false`.

The body semantics are not a free assumption: they are generated from the typed program representation. In the initial straight-line profile, each assignment introduces a symbolic value, each assertion adds a proven path condition, and return binds the symbolic result used by postconditions.

## 3. Verification-condition generation

For each function, the compiler creates the following obligations:

1. **Input well-formedness:** every argument is inside its declared scalar type range.
2. **Precondition definedness:** evaluating a precondition does not itself overflow or divide by zero.
3. **Precondition consistency:** all preconditions can hold together for at least one valid input.
4. **Local initialization:** each initializer is type-correct and fits the declared type.
5. **Assertion validity:** each `assert A` follows from the current path assumptions.
6. **Operation safety:** intermediate arithmetic remains in range; divisors are non-zero.
7. **Return validity:** the returned expression satisfies its declared result type.
8. **Postcondition validity:** each `ensures Q` follows from preconditions, body semantics and the return binding.

An obligation `G` is discharged by asking the solver whether:

`Assumptions ∧ ¬G`

is satisfiable. Unsatisfiable means `PROVEN`; satisfiable means `REFUTED` with a model; unknown means the compiler refuses to proceed.

## 4. Arithmetic semantics

The prototype models fixed-width integers as mathematical SMT integers plus explicit range obligations. For a `u8` result `r = a + b`, the engine must prove:

`0 ≤ r ≤ 255`

The program is rejected when wraparound would occur. This keeps source arithmetic semantics independent from a CPU's implicit modular instruction behavior.

`usize/isize` bounds depend on target pointer width. The proof configuration includes this width; a proof generated for a 64-bit target cannot be silently reused for a 32-bit target.

Division and remainder require a non-zero divisor. Non-linear arithmetic, unsupported functions and quantifiers may cause solver uncertainty; uncertainty is not acceptance.

## 5. Loop and recursive proof obligations (specified, not yet implemented)

A future loop profile must require:
- an invariant `I` established before entry;
- invariant preservation for every iteration;
- a loop-exit condition sufficient for the enclosing postcondition;
- a well-founded variant that decreases on each iteration and is bounded below.

For recursive functions, the compiler needs a termination measure or an explicitly declared coinductive/productivity contract. A loop without a proven invariant and termination policy is not accepted in the strict profile.

## 6. Refinement types

For `type Port = u16 where self < 1024`, a construction boundary generates a proof obligation that the value satisfies the predicate. The refinement predicate is then added to the value's logical context. A cast, deserialization or foreign return does not manufacture a proof.

Refinement proof metadata is tied to the defining type version and predicate hash. Changing a predicate invalidates dependent proof evidence.

## 7. Ownership, regions and state machines

The Proof Engine consumes ownership/type-checker facts rather than inventing them. The ownership checker must prove that:
- every linear value has one active owner;
- consumed values are never read or consumed again;
- borrows do not outlive the owner;
- mutable borrows are exclusive;
- region-bound references do not escape reclamation;
- resource state transitions match the declared state machine.

These are compile-time judgements and must be lowered to explicit HIR/MIR facts before the Proof Engine can attest to them.

## 8. Effects and trust boundaries

The effect checker computes a call-graph effect closure. A function cannot claim `pure` if it calls an effectful function or uses an undeclared capability. Explicit markers such as `::` are syntax evidence, not proof of safe effect behavior.

Foreign code is a trust boundary. Wrapper pre/postconditions validate boundary values but cannot establish the internal correctness of an arbitrary C/C++ implementation. The final proof report lists foreign assumptions and imported axioms.

## 9. Solver protocol and fail-closed policy

Each solver request includes:
- normalized verification condition;
- target integer widths and data model;
- imported axioms and their content hashes;
- timeout/resource budget;
- solver name and exact version;
- source and IR hash.

Possible results:
- `unsat` → `PROVEN`;
- `sat` → `REFUTED`, including a counterexample when available;
- `unknown`, timeout, crash, missing solver or unsupported theory → `UNKNOWN`.

A missing proof is never converted to a warning in release mode. Interactive tooling may show the obligation and a suggested missing invariant, but must not silently weaken the contract.

## 10. Proof evidence and reproducibility

The current prototype emits a structured report bound to the SHA-256 hash of the exact source text and records the compiler version, Z3 version, target pointer width and solver timeout. This is an audit record, not yet a portable proof certificate.

The next trust milestone is a canonical proof-certificate format and a small independent checker. The compiler must not trust a cached result unless source, target, compiler, solver, axioms, IR and resource settings all match the cache key exactly.

## 11. Trusted computing base

The initial proof result depends on:
- lexer/parser correctness;
- AST and type-checker correctness;
- verification-condition generation correctness;
- translation of the supported expression subset into Z3;
- Z3 solver correctness and version;
- built-in type axioms and target data layout.

The future native proof claim also depends on lowering correctness, optimizer preservation, code generator correctness, assembler/linker behavior, ABI and the hardware execution contract. These require separate conformance tests and/or independent validation.

## 12. Current implementation boundary

Implemented:
- lexer with source spans and explicit operators;
- predictive parser for modules and pure scalar functions;
- AST for literals, names, old(), unary/binary expressions, let/assert/return;
- SMT checks for scalar contracts, arithmetic range and division safety;
- counterexample reporting and fail-closed treatment of unsupported effects.

Not implemented:
- full type/refinement system, structs, generic types, quantifiers, loops, control-flow graphs, alias/borrow analysis, regions, channel protocols, foreign wrapper generation, proof certificates, HIR/MIR/LIR and native code generation.

Run the current proof slice:

```bash
python -m pip install -e ".[proof]"
ynifedc prove examples/safe_increment.ynf
```
