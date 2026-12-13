# Repository audit baseline — Ynifed

- Snapshot: 2026-12-13 (UTC)
- Base: `main`
- Git tree SHA: `258fc147420bd5b6ff26057b3139e1a26b46684855da3a2e7f8d89d6625fd711`
- Inventory: 193 tracked files; 80 directories; 273 total entries.
- Project profile: Preserve the distinct Python decision archive, C11 federation manifest language, .ynq data language alpha, Reaper-owned Nexus/query layer and Ynifed-Core proof compiler. Keep their contracts and maturity states separate.

## Inventory interpretation

The CSV lists every tracked file in the captured tree. Owner area and role are provisional path/extension hints. They are not confirmed owners or a claim that the file is in active runtime use. Lifecycle is `REVIEW_REQUIRED`, relationships `UNMAPPED`, and risk `UNASSESSED` until references, APIs, schemas, build graphs, workflows and runtime paths are checked.

## Governance and CI snapshot

- Existing playbook PR: [#86](https://github.com/Ivan-VHS/Ynifed/pull/86).
- Ruleset finding: An active branch ruleset exists, but its `rules` array is empty; no required status checks, review or deletion restriction were configured in that ruleset.
- Playbook PR checks: 6 of 6 checks succeeded for the playbook PR (including tests, C11 realization inventory and identity checks).
- An active ruleset with no rules is not evidence of protected main. Required PR, review and status-check enforcement remains a blocker.

## Ten-stage ledger

| Stage | State | Closure evidence |
|---|---|---|
| I. Main protection | BLOCKED | Non-empty enforced ruleset covering default branch, required checks, PR gate and controlled bypass |
| II. File inventory | STRUCTURAL PASS; SEMANTIC OPEN | Named owner, purpose, lifecycle and references for every file |
| III. Canonical documents | OPEN | Approved source-of-truth map per subsystem and format |
| IV. Implementation consolidation | OPEN | Proven duplicate/conflict register and compatibility tests |
| V. Architecture | OPEN | Approved boundaries, contracts, data formats and dependencies |
| VI. Documentation | OPEN | README/spec/developer/security/changelog parity |
| VII. CI | PARTIAL PASS | All critical build, test, static-analysis and packaging gates green and required |
| VIII. Security/IP | OPEN | Dependency/license/secret-history/third-party and data-handling review |
| IX. Technical debt | OPEN | Evidence-backed P0–P3 register with owners and acceptance criteria |
| X. Release | BLOCKED | Independent review, required checks, merge, tag and reproducible artifact |

## Next actions

1. Establish and verify actual default-branch protection; do not rely on an empty ruleset.
2. Replace provisional ownership with named owners and map files to the actual source, schema, contract, workflow and runtime dependencies.
3. Mark maturity accurately (implemented, experimental, planned, unsupported); do not merge separate language/runtime surfaces by naming similarity.
4. Consolidate only with migration, compatibility and recovery tests.
5. Complete independent security/license review and release verification before tagging.


## Main-branch protection remediation

- P1: [#90 — enforce default-branch review and required CI protection](https://github.com/Ivan-VHS/Ynifed/issues/90). This issue is an administrator action; branch protection/ruleset writes are not available through the connected GitHub integration in this session.


## Security policy

Added `SECURITY.md` in this audit branch to define private vulnerability reporting, safe evidence handling and project-specific security invariants. GitHub private vulnerability reporting is conditional: use it only when the repository setting is enabled; no contact address or response-time guarantee is invented.


## Security policy

- Added `SECURITY.md` in this audit branch for private vulnerability reporting, safe evidence handling and local data boundaries. No reporting address or response-time SLA is invented.


## Technical debt register

See [`DEBT_REGISTER.md`](DEBT_REGISTER.md) for confirmed P1 blockers, P2 follow-up work and the evidence boundary for P0/P3 classification.
