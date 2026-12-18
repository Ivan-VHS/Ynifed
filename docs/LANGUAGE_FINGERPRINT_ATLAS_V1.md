# Ivan-VHS language fingerprint atlas v1

**Purpose:** keep every repository-owned language distinct by its semantic object, type system, evaluation model, effect boundary and visual grammar.  
**Status:** portfolio architecture record; it does not claim that proposed frontends are implemented.

## 1. Non-negotiable rule

A language is not differentiated by renaming keywords. Its identity is the thing it models and the rules that make a program meaningful. Each language below must have its own:

1. primary semantic object;
2. value and type algebra;
3. evaluation or validation model;
4. state and effect rules;
5. failure vocabulary and source diagnostics;
6. canonical source shape and file extension;
7. conformance corpus.

Shared JSON, hashes, UTF-8 rules and version labels are transport conventions, not shared language semantics. No portfolio-wide grammar, AST, standard library or implicit runtime is to be imposed.

## 2. Repository language identities

| Owner | Language / surface | Primary object | Semantic center | Source shape |
|---|---|---|---|---|
| Ynifed | YNI (.yni) | directed repository graph | typed edges, maturity, bounded reachability | declarations plus graph relations |
| Ynifed | Ynifed Data Language (.ynq) | typed record collection | entity invariants, exact values, predicate scan | schema ribbon and record/query sigils |
| Ynifed | Ynifed-Core (.ynf) | proof obligation | preconditions, postconditions and proof result | contract-bearing proof module |
| OPlague | OPL (.opl) | inspected artifact | bounded static evidence extraction | inspect/require/report |
| OPlague | OPQ (.opq, proposed) | evidence case tape | immutable observations, correlations and case sealing | ordered forensic directives |
| Pytyliki | PFL (.pfl, textual frontend proposed) | measurement DAG | units, provenance, atomic generations | typed observation/derivation graph |
| Pytyliki | Iron Syntax (.iron) | recognized hardware record | exact record vocabulary and source positions | one record per physical line |
| VentuSample | VAS (.vas) | offline DSP chain | validated modules and transactional buffer commit | ordered processor chain |
| VentuSample | VSN (.vsn, proposed) | musical score | bars, pulses, chops, tempo map and offline print | staff-like event grid |
| MEMENTO | RIFT (.riftlog, proposed notation) | temporal workspace event | lifecycle transitions, injected time and reversible snapshots | append-only event tape |
| Kaskad | K3 / K3-Lab (.k3lab, proposed) | exact mathematical claim and witness | positional arithmetic, assumptions and epistemic state | calculation and research ledger |
| DAK | DAK Boot Atlas (.dakboot, proposed descriptor) | boot-stage dependency | ordered handoffs, memory budgets and evidence maturity | numbered stage table |

## 3. Deliberate non-overlap

- YNI describes *which repositories relate*; it does not inspect files or evaluate measurements.
- Ynifed Data Language stores and queries typed business records; it is not a repository graph or an evidence-inspection plan.
- OPQ records *what was observed in an artifact case*; it does not calculate a general measurement DAG.
- PFL derives values from supplied measurement snapshots; it does not open driver packages or mutate host hardware.
- VAS transforms an in-memory audio buffer through a known DSP catalogue; VSN places musical events on a score-time grid.
- RIFT changes versioned attention records over an explicit time axis; it does not act as a mathematical proof ledger.
- K3-Lab distinguishes definitions, derivations, finite computations, counterexamples and review status; a computed witness is not automatically a proof.
- DAK Boot Atlas describes static boot dependencies and budgets only. DAK's general policy/source semantics remain owned by the existing Reaper integration.

## 4. Protected surfaces

**Reaper is explicitly out of scope.** Do not edit its repository, compiler, runtime, grammar, tests, documentation or release configuration.

The SAM merge controller uses Reaper as its canonical readable policy and mirrors that policy into other implementation languages. Those mirrors are compatibility implementations, not independent language products. They remain unchanged in this programme so policy parity and the Reaper exclusion are not broken.

DAK's boot descriptor is not a replacement source language. It can describe static boot ordering and resource declarations, but cannot define expressions, system policy, privileged effects or executable kernel behavior.

## 5. Originality and compatibility policy

The objective is to avoid one generic brace-based scripting language appearing under several project names. New syntax proposals use different semantic primitives and source shapes. This is a design distinction, not a legal or mathematical proof that no outside language has ever used a similar token. Before a public stable release, each proposed grammar still needs a focused prior-art review.

Existing v1 parsers and serialized data stay authoritative until a versioned parser, migration plan, positive/negative fixtures and CI evidence are accepted. A sample file in this branch is a design fixture, not an executable feature claim.

## 6. Release gate for every new language profile

A profile cannot be marked implemented until the owning repository provides:
- a versioned lexical and formal grammar;
- normative value, type, state and effect semantics;
- a parser and typed intermediate representation;
- stable diagnostics with byte spans and phase identifiers;
- explicit resource limits and fail-closed behavior;
- valid, invalid, boundary and compatibility fixtures;
- tests on the actual implementation and a documented command;
- an explicit bridge to other repository contracts, if one is genuinely needed.

No language may borrow another language's parser or silently inherit its semantics merely because both happen to use C, C++, Python or JSON.
