# Ynifed repository instructions

Read `AGENTS.md` first. It defines the cross-repository work router, code style, verification evidence and canonical project boundaries. Also consult `.github/instructions/language-harness.instructions.md` for file-specific requirements.

## Product and ownership

- Ynifed is a set of separately bounded surfaces: the legacy Python decision archive, native C11 YNI federation-manifest language, database-only Ynifed Data Language alpha, Reaper-owned Nexus policy/query layer and Ynifed-Core proof compiler.
- Do not imply that one surface replaces another. Keep maturity, implementation status and ownership explicit.
- Reaper remains canonical for cross-project policy and shared application/query semantics. The native C11 YNI implementation owns its documented manifest ABI.
- Keep local decision data local unless a user explicitly requests a versioned export. Never add telemetry or hidden network transmission.
- Preserve append-only history, optimistic revision checks, schema versions, deterministic serialization and crash-safe writes.

## Agent workflow

- Inspect the relevant contract, source, callers and tests before changing a type or wire format.
- Prefer focused implementation and tests over speculative scaffolding.
- For each behavior change, add malformed-input, boundary, stale-revision and failure-path cases as applicable.
- Distinguish successful test fixtures from claims of general formal proof or production compiler completeness.
- Use only commands that exist in the repository; report exact commands and actual results.
- Do not merge, bypass required checks or fabricate hardware, proof or release evidence.
