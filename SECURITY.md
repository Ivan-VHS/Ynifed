# Security policy

## Supported versions

Security fixes are developed for the latest stable 1.x release.

## Reporting a vulnerability

Do not publish database contents, private snapshots, signing keys or suspected vulnerabilities in a public issue. Use GitHub's private vulnerability reporting for this repository. Include the affected version, reproduction steps and impact where possible.

## Data handling

Ynifed stores its database locally and has no network upload feature. Snapshot text, metadata and exports may contain confidential engineering information. Protect database files, backups and exported HTML/JSON/GraphML/SVG documents with the same access controls as the source material.

The audit feature uses HMAC-SHA256 with a shared secret. Keep YNIFED_AUDIT_KEY outside the database and backups. Anyone holding that key can create valid audit entries; HMAC does not provide public-key non-repudiation.
