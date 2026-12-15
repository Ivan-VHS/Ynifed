---
applyTo: "**/*.py,**/*.rpr,**/*.ynq,**/*.ynf,**/*.yni,**/*.c,**/*.h,**/*.swift,**/*.sh,**/*.s,**/*.asm,**/*.js,**/*.html,**/*.css"
---

# Ynifed — language-aware engineering harness

Read `AGENTS.md`, `.github/copilot-instructions.md`, the decision/archive schema, YNI manifest contract and compiler proof specification before editing.

## Language ownership and rules

- **Reaper (`.rpr`)** owns cross-project policy and the Nexus application/query semantics. Keep its contract authoritative.
- **Python (`.py`)** owns the retained decision archive and host tooling. Preserve immutable history, optimistic version checks, explicit timestamps and deterministic serialization.
- **YNI native C11 (`.c`, `.h`)** owns the federation-manifest implementation and ABI. Validate all lengths, tags, versions, integer arithmetic and ownership; preserve stable field IDs and wire format.
- **Swift (`.swift`)** is a client/adapter surface. It must call the documented native contract instead of creating a parallel persistence or policy implementation.
- **Assembly (`.s`, `.asm`)** is limited to the documented native bridge. Preserve stack/register/ABI rules and keep the C reference path available.
- **Shell (`.sh`)** is build/release glue. Make artifact paths explicit and verify distribution hashes.
- **JavaScript/HTML/CSS** are presentation or integration layers. Treat local archive data as sensitive and avoid sending it to remote services.

## Verification gates

- Python: run focused unit tests, package build and archive/SQLite tests.
- C11: run CMake/CTest, strict warnings and sanitizer matrices where available; test malformed and truncated manifests.
- Swift: run the existing Swift package tests and native bridge conformance.
- Reaper: run parser/conformance fixtures and compare the canonical policy contract.
- Assembly: verify the exact target ABI and native boundary tests.
- Check persistence replay, version conflicts, missing fields, invalid schema versions and interrupted writes.
- Separate a successful proof/compiler fixture from a production compiler claim. Record exact commands and actual CI evidence.