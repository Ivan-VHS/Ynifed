# Reaper-native migration contract

**Status:** planning contract; Python cutover is not complete.  
**Target:** Reaper for canonical language/contract semantics and workflow orchestration; native C11 and explicit solver adapters for persistence and proof backends.

## What must move

Migrate the Python decision archive, Python Ynifed-Core frontend/proof engine, command-line entry points, tests and release packaging. Keep the existing YNI C11 lexer/parser/validator/tracer and native decision APIs as native components. Do not conflate the decision archive, YNI graph language and proof compiler into one runtime.

## Target architecture

- Reaper owns canonical record validation, lifecycle rules, contract normalization, diagnostics, deterministic planning and proof-obligation interchange.
- Native C11 owns bounded local data access and the stable decision-archive ABI. SQLite access stays behind a versioned interface with explicit transactions and revision checks.
- SMT solving is a replaceable external/native adapter behind a stable query/result schema. Reaper must be able to report solver_unavailable distinctly from proved, disproved and unknown; no proof may be claimed when a solver did not run.
- YNI remains its separate C11 graph language and retains its canonical syntax and read-only semantics.

## Required migration gates

1. Freeze golden vectors for archive capture, optimistic revision checks, timeline ordering, audit-chain verification, import/export and corruption recovery.
2. Freeze contract fixtures for every supported .ynf construct, type rule, precondition, postcondition, arithmetic boundary and diagnostic.
3. Implement Reaper-native record/contract modules and bind them to the C11 archive API.
4. Put solver adapters behind a versioned protocol; test solver-present, solver-absent, timeout, unknown and malformed response behavior.
5. Port both CLI commands, tests and desktop workflows to native/Reaper entry points.
6. Remove Python optional dependencies and packaging only after parity tests and a Python-absent clean CI job pass.

## Definition of done

A clean environment without Python can create, inspect, verify, export and restore decision records; check the declared .ynf subset; run all native tests; and package the Workbench. Proof status remains evidence-based and never inferred from a successful parse.
