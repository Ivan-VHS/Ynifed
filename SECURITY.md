# Security policy — Ynifed

## Scope

This policy covers vulnerabilities in code, build/release automation, schemas, package handling, documentation tooling and supported integrations in this repository.

## Reporting a vulnerability

Please do not publish credentials, exploit details or unpatched vulnerability reports in a public issue or pull request.

Use GitHub's **Report a vulnerability** / private vulnerability reporting facility for this repository when it is enabled. If that option is unavailable, contact the repository maintainer privately through GitHub and include a concise description, affected revision or path, impact and a safe reproduction. Avoid including real secrets or private user data in the report.

## Handling

Reports are assessed for reproducibility, impact and affected versions. Fixes should include a regression test where practical and should be released with an appropriate security note. Do not assume that removing a secret from the current branch invalidates copies in Git history; rotate/revoke exposed credentials immediately.

## Safe development

- Never commit API tokens, passwords, private keys, certificates or real environment files.
- Keep GitHub Actions permissions minimal and do not expose secrets to untrusted pull-request code.
- Treat imported files, archives, manifests and generated artifacts as untrusted input.
- Keep security claims limited to the behavior actually tested.
