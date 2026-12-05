# Ynifed Contract Architecture

## Contract-first execution model

A contract is a set of explicit conditions that constrain a program boundary. A function declares:
- **Preconditions** (`requires`): caller obligations.
- **Postconditions** (`ensures`): guarantees established by the function.
- **Invariants**: properties that must hold throughout an object's valid lifetime.
- **Effects**: capabilities and state changes visible to callers.
- **Ownership rules**: who owns, borrows, transfers and consumes a resource.
- **Resource bounds**: limits for memory, stack, time or protocol payloads.

A contract is not true merely because it is written. The compiler must generate obligations from the typed program semantics and prove them under the declared assumptions.

## Proof judgement

For a function with precondition `P`, body `B` and postcondition `Q`:

`TypeBounds ∧ P ∧ Defined(B) ∧ Semantics(B) ⇒ Q`

The precondition set must be satisfiable. A contradictory precondition is rejected rather than accepted vacuously.

## Proof outcomes

| Outcome | Meaning | Strict compile gate |
|---|---|---|
| PROVEN | The negated obligation is unsatisfiable under the recorded assumptions | Accept this obligation |
| REFUTED | The solver found a counterexample | Reject |
| UNKNOWN | Timeout, unsupported expression/theory, missing solver or uncertain result | Reject |

Every compilation unit must have every required obligation in PROVEN status. No warning or user override turns UNKNOWN into success in release mode.

## Checked arithmetic

Fixed-width integer expressions are modeled with mathematical integers plus generated range obligations. For `u8`, every result must satisfy `0 <= value <= 255`. This prevents accidental machine-level wraparound from being mistaken for valid arithmetic.

`usize/isize` range depends on target pointer width. Proof results are target-bound and cannot be reused under a different data model.

## Source proof slice

The current verifier accepts straight-line pure scalar functions. It checks input ranges, precondition consistency, local initialization, assertions, arithmetic safety, return ranges and postconditions. Unsupported effects or syntax return UNKNOWN.

## Future proof obligations

The complete language requires additional proof systems for:
- loop invariants and termination variants;
- recursive termination or productivity;
- ownership, borrowing, aliasing and region escape;
- state-machine transition validity;
- channel protocols and ownership transfer;
- refinement construction and module boundary validation;
- FFI assumptions and effect capabilities;
- optimizer/lowering preservation from HIR through machine code.

## Trust boundary

A solver result is conditional on the correctness of:
- parser and type checker;
- semantic model and verification-condition generation;
- SMT translation and solver;
- imported axioms and target data layout.

The present report includes the exact source hash and solver version but is not yet an independently checkable proof certificate. A portable certificate format and independent checker are explicit roadmap requirements.

A proof of source obligations does not automatically prove the compiler, linker, solver, foreign code, physical hardware or environmental assumptions. Native claims require additional end-to-end target evidence.
