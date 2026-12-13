# Unified Documentation and Semantics Standard

**Canonical specification:** [Ivan-VHS Unified Documentation and Semantics Standard v1.2](https://github.com/Ivan-VHS/DAK/blob/main/docs/UNIFIED_DOCUMENTATION_STANDARD.md).

This local adapter applies the shared documentation policy to Ynifed's independently bounded subsystems. It is not a new execution architecture and does not merge component ownership.

## Ynifed application

- **Canonical owners:** Decision Archive contract; YNI grammar, C11 ABI and federation manifest; Ynifed Data Language (.ynq) specification; Reaper-owned Nexus contracts; Ynifed-Core proof/compiler specification; per-component tests and status matrix.
- **Compression:** remove repeated descriptions while preserving grammar, types, null/empty behavior, validation order, ABI layout, ownership, persistence and exact subsystem maturity.
- **Monolithization:** give each subsystem one complete topic module and one owner. Use architecture maps and cross-links to explain boundaries; do not combine their contracts into a single vague product description.
- **Unification:** use common status/evidence language, but retain each language's syntax, execution model, schema IDs and runtime guarantees. The Python archive, C11 YNI, .ynq alpha and Reaper Nexus remain separate surfaces.

A contract or parser for one subsystem does not prove another subsystem's runtime behavior. Use [Documentation Control](DOCUMENTATION_CONTROL.md) and [Documentation Compression and Integrity Standard](DOCUMENTATION_COMPRESSION_STANDARD.md) for local rules.
