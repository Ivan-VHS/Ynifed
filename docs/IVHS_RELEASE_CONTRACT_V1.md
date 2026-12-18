# IVHS Application Release Contract v1

Every desktop application release uses one portable archive:

`ivhs-<product-id>-<platform-id>.zip`

Supported platform identifiers: `windows-x64`, `linux-x64`, `macos-x64`, and `macos-arm64`. Repositories may publish only platforms that their CI builds and validates on an actual matching runner.

Each archive contains its application payload, required runtime dependencies, notices and `ivhs-app.json`. The manifest binds product ID, version, repository, source commit, operating system, architecture and entrypoint. Its schema is `schemas/ivhs.application-release.v1.schema.json`.

Every GitHub Release also contains `IVHS-RELEASE-MANIFEST.json` and `SHA256SUMS.txt`, indexing the published archives and their SHA-256 digests. The GitHub Release asset digest is the installer’s primary publisher-integrity signal; checksums are portable verification evidence.

Use `scripts/ivhs_release.py package` after staging a complete runtime bundle, and `scripts/ivhs_release.py finalize` after collecting all platform archives. Never relabel a binary built for another OS or architecture, and never advertise a target until its native build, smoke test and package checks succeed.
