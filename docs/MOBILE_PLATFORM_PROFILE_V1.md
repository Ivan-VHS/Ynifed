# Mobile Platform Profile v1

## Product boundary

Ynifed is a decision-context archive with a CLI, durable local storage and review/export workflows. The appropriate first mobile deliverable is a read-only context and timeline viewer over explicit exported snapshots—not a direct mobile port of the database/CLI.

## Verified implementation baseline

- The current product provides local CLI operations, SQLite-backed records, EVSP archives, JSON/GraphML exports and an HTML dashboard.
- No Android/iOS project or mobile package is present.
- Regular CI has passed on a recent main commit. Native polyglot CI exposed a Git object-format incompatibility: the repository uses SHA-256 objects while the hosted checkout client attempted SHA-1; the mobile-readiness branch now downloads the exact source archive instead of relying on Git checkout.
- No release is published yet.

## Strengthening priorities

1. Define a versioned, read-only mobile export format from existing context snapshots.
2. Verify schema, CRC, hashes, size limits and relationship types before display.
3. Keep write, lifecycle mutation, signing and database access out of the initial mobile viewer.
4. Support offline timeline, decision alternatives, provenance and source-location links.
5. Respect device lifecycle, local privacy, dynamic type and screen-reader navigation.
6. Preserve unknown timestamps, stale source locations and unresolved references explicitly.
7. Fix CI source checkout so native C/assembly/Swift validation actually runs before considering release.

## Build and release gates

- First: repair branch/ref checkout in the native polyglot workflow and get C/assembly and Swift tests green.
- Then: implement a stable read-only export contract and mobile fixture tests.
- Candidate: real-device offline import, integrity rejection and large-archive performance.
- Release: signed packages, schema support matrix, provenance and a tested import/export migration policy.

## Not claimed

The HTML dashboard is not a native mobile application. Read-only viewing must not silently mutate decision history.
