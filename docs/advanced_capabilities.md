# Retained decision archive capabilities

This document describes the earlier Python decision archive subsystem. It is retained for compatibility and is separate from the Ynifed-Core language compiler.

## Current capabilities

- **Decision snapshots:** immutable identities, revisions, alternatives and project context.
- **Lifecycle:** proposed, active, accepted, abandoned and superseded states with transition history.
- **Temporal graph:** typed relations, temporal validation and cycle prevention.
- **EVSP v1:** binary archive with magic/version, size limits, CRC32 and atomic writes.
- **SQLite:** schema v3, foreign keys, WAL, synchronous=FULL, transactional writes and consistent backups.
- **Decision audit:** SHA-256 append-only chain with optional GPG detached signatures.
- **IDE context:** repo-relative file/line bindings and a stdio LSP hover primitive.
- **Insights:** deterministic text/marker comparisons, aggregate project signals, HTML/SVG reports and explainable risk heuristics.
- **Git inventory:** read-only candidate listing.

## Boundaries

Covenant and temporal diff are lexical/advisory tools, not semantic proofs. Project signals are aggregates of supplied markers, not health or burnout diagnostics. Architecture risk is a rule-based index, not a calibrated probability. Git inventory does not delete refs. SHA-256 and optional GPG signatures do not provide an external trusted timestamp.

The archive's Python package is not the Ynifed language runtime. Language grammar, proof semantics and compiler behavior belong to Ynifed-Core and are documented in the language specification and Proof Engine design.

## Verification

```bash
python -m unittest discover -s tests -v
```
