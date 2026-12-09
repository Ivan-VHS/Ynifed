# Contributing to Ynifed

Keep changes within the repository's documented ownership and compatibility boundaries.

## Review and approval

- Register substantial changes with their exact base/head revision, scope, evidence and rollback plan.
- CI status is technical evidence, not independent approval.
- An ordinary change requires one independent reviewer; a high-assurance change requires two independent reviewers, with at least one independently verified test/build/proof result.
- Authors, co-authors and bots do not count as independent reviewers. Any new commit invalidates the old approval.
- Preserve rejected and revoked decisions; never silently overwrite the audit trail.

## Amounts and budgets

Follow [the approval, amounts and language policy](docs/APPROVAL_BUDGET_LANGUAGE_POLICY_V1.md). Money thresholds are deliberately unconfigured. Do not authorize non-zero spending until the project owner sets the currency, total budget and approval bands. Store money as integer minor units, not floating point.

## Language choice

C, C++ and C# are all permitted where the module owner, target, runtime and toolchain support the choice. No language migration is mandatory. The build manifest is the source of truth for compiler/SDK versions; actual support requires a real build and test run. Preserve the project's existing semantic, ABI, persistence, data and security contracts.

## Policy status

The machine-readable policy is `governance/approval-policy.v1.json`; its schema is `schemas/approval-budget-language-policy.v1.schema.json`. These files document governance but do not activate GitHub branch protection or required checks by themselves.

The active repository review gate is [PNO independent approval](docs/INDEPENDENT_APPROVAL_PROTOCOL.md). Every counted approval must use a valid PNO-REVIEW v1 attestation for the exact head SHA; author, co-author and bot reviews do not count. The PNO check must be added to the active GitHub Ruleset by a repository administrator before it is treated as enforced.
