# Reaper integration boundary v1 — Ynifed

**Relationship:** `source_contracts` · **Maturity:** `source_only`  
**Machine-readable profile:** `.architecture/reaper-integration-profile.v1.json`  
**Portfolio registry:** [Reaper ecosystem registry](https://github.com/Ivan-VHS/Reaper/blob/main/.architecture/ecosystem-repository-registry.v1.json)  
**Shared code baseline:** [Ivan-VHS Code Style v1.1](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_CODE_STYLE.md)

## Ownership

Reaper owns general-purpose language semantics, compiler policy and cross-repository federation policy. Ynifed owns the decision archive, alternatives, lifecycle, provenance, durable records, YNI manifest grammar and read-only impact traces. The bounded YNI C11 frontend remains a manifest parser, not a fifth general-purpose language.

The existing host-I/O compatibility adapter stays within its documented archive, SQLite, filesystem and Git scope. Do not expand it into a new product language or general runtime.

## Runtime status

The `.rpr` files are Reaper-owned source contracts. Their presence, static source checks or a path/layout workflow do not by themselves establish execution by a pinned Reaper runtime. Promote this relationship only after CI executes the pinned Reaper parser/runtime against positive, negative and boundary fixtures and records the result.

## Shared engineering rules

Follow the [cross-repository Code Style](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_CODE_STYLE.md) plus Ynifed's local `AGENTS.md` and workstream map. Preserve IDs, temporal relations, WAL/backup behavior, archive compatibility, provenance and audit-chain continuity. Read-only manifest traces never imply a write, credential, network, device or command capability.
