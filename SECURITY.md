# Security Policy

## Scope

This policy covers the current `main` branch and published release tags of Ynifed, including its native components, decision archive, local database surfaces, schemas and repository automation. Component maturity must be checked before assuming that a planned or experimental surface is deployed.

## Reporting a vulnerability

Do not publish credentials, private decision records, personal data, exploit details or weaponizable proof-of-concept material in a public issue or pull request.

Use GitHub private vulnerability reporting for this repository when it is enabled. If it is unavailable, contact the repository maintainer through a private GitHub channel and share only the affected commit, component, platform, concise reproduction steps, impact and sanitized evidence. Do not include production data or live secrets.

## Data and remediation principles

- Preserve local data ownership and explicit consent boundaries.
- Treat imported archives, database files, manifests and query inputs as untrusted until validated.
- Report suspected data loss, unauthorized disclosure or integrity failures with a minimal sanitized reproducer.
- Do not infer that a file is safe merely because it is stored locally.

## Response and disclosure

Reports are triaged for reproducibility, scope, affected versions and impact. There is no guaranteed response time or long-term-support commitment. Coordinate public disclosure after a fix or mitigation is available.
