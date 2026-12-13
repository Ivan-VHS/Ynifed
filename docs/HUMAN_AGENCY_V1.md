# Human Agency — Ynifed Native Data Workspace

The `native/agency/` directory adds a bounded C11 record-state engine. It is intentionally separate from YNI's federation graph and from Reaper-owned Nexus/NQL execution.

## Implemented

- Typed keyed records with revision history, restore and stale-safe what-if preview.
- Deterministic logical-clock merge.
- Open line-oriented state export and source-attributed probe explanation.
- Capability-limited action planning, attention budget, scoped/expiring context and privacy erasure.
- Example `database/examples/human-agency.ynq` and federation contract `language/examples/human-agency.yni`.

## Verify

```sh
make -C native/agency test
make -C native test
```

## Boundaries

The native module is bounded in-memory state; it is not a durable transactional database, WAL/MVCC engine or network sync service. YNI continues to describe federation relationships and does not fetch repositories or execute remote code. The example .ynq file is a fixture and must pass the existing parser before being treated as accepted production syntax.
