# Native Application 2026 — Ynifed implementation contract

**Product profile:** Local engineering decision archive and YNI repository-graph workbench.

> This contract separates verified implementation from roadmap criteria. It is not a claim that all 2026 capabilities are shipped.

## Product boundary

SQLite decision archive, C11 YNI parser/tracer and bounded contract-analysis prototype.

**Technology surfaces:**
- Python desktop and archive adapter
- SQLite local persistence and versioned exports
- C11 YNI lexer/parser/validator/tracer
- Bounded Reaper contract integration

**Current evidence:**
- `README.md`
- `src/ynifed/storage.py`
- `native/src/ynifed.c`
- `native/decision/`
- `src/ynifed_core/`

**Non-goals:**
- No remote GitHub mutations, credentials, device access or driver operations from YNI
- No arbitrary-code execution from declarative manifests
- No merge-controller responsibility; peer repositories retain ownership

## Architecture contract

One-way dependency direction: Domain → Platform adapters → Persistence/IPC → Presentation. Domain transitions and records remain authoritative; the UI is a projection and command surface only.

| Layer | Requirement |
|---|---|
| Domain core | Typed records, pure projections, explicit state transitions and bounded inputs. |
| Platform abstraction | Narrow adapters; OS-specific details do not leak into domain records. |
| Persistence | Local source of truth, versioned schemas, atomic save/restore and explicit recovery. |
| Worker/I/O | Bounded async disk/search/index work; no synchronous I/O on the UI thread. |
| Presentation | Native UI and immutable snapshots; keyboard and accessibility semantics are first-class. |
| Shell | Optional and opt-in; notifications and deep links map to validated domain commands. |

## Implementation maturity

| Capability | Status | Evidence-based note |
|---|---|---|
| native ui | **PARTIAL** | The Workbench is a desktop application over the local decision archive; the YNI native surface is a separate C11 tool. |
| local first | **IMPLEMENTED** | SQLite archive, revision history, local exports and append-only audit records are local-first; server sync is not present. |
| command palette | **PLANNED** | Search and navigation should be keyboard-first without expanding YNI's read-only semantics. |
| shell integration | **PLANNED** | Deep links may open records read-only; remote or privileged actions remain outside Ynifed. |
| gpu materials | **NOT_APPLICABLE** | Decision histories and graph traces prioritize legible, deterministic visualizations. |
| accessibility | **NOT_VERIFIED** | The desktop interaction model needs an explicit keyboard and screen-reader audit. |

## Visual language and graphics

Semantic tokens: `design-system/native-application-2026.tokens.json`. Project mark: `assets/native-2026/ynifed-mark.svg`. The tokens extend the existing IVHS Triad 22 palette.

- Use Bento layout only for summaries and navigation; preserve stable reading order and reflow at narrow widths.
- Liquid Glass is limited to non-content navigation and floating controls, with an opaque fallback.
- Records, audit trails, task descriptions and evidence stay on high-contrast opaque surfaces.
- Spring motion is interruptible; Reduced Motion removes spatial movement.
- Icons use self-contained SVG, a 24-unit grid and 1.5-unit strokes.

## Local-first data and task semantics

User data remains locally available. Each mutation has an explicit result, idempotency rule and revision policy. Save/restore is atomic. Undoable changes retain complete before/after snapshots. A local outbox is not a remote transport, peer discovery or delivery receipt.

## Intent and shell interaction

A command palette is a navigation/action surface, never a second business-logic engine. Every command routes to a typed domain operation. Notifications and deep links must be opt-in, validated and deterministic; visibility changes must not mutate domain state.

**Product boundary:** Ynifed owns durable decision context and YNI manifest semantics. It is a bounded local archive, not a remote automation agent.

## Performance, security and accessibility targets

| Metric | Target | Qualification |
|---|---:|---|
| Cold start to first usable frame | ≤ 250 ms | Target only; pinned hardware required. |
| Idle average CPU | ≤ 0.1% | Event-driven idle over a documented 60-second interval. |
| Search p95 | ≤ 50 ms | Fixed corpus and cold/warm cache result. |
| Frame pacing | Match display refresh up to 240 Hz | Only when renderer and platform support it. |
| Idle memory | Project-specific | No unmeasured figure is claimed. |

Use OS credential stores. Any later network path requires TLS 1.3, strict certificate validation and explicit consent. Primary text must meet WCAG AA 4.5:1, with 7:1 as enhanced target; pointer targets are at least 44 px; text scales to 200%; focus and screen-reader semantics remain available.

## Verification and release acceptance

- CI validates the profile, design tokens, contrast and SVG integrity.
- Test malformed records, duplicate/stale mutations, atomic save/restore, undo and crash recovery.
- Add visual snapshots for themes, high contrast, reduced motion and supported DPI scales.
- Measure startup, idle CPU, memory, search and frame pacing before promoting goals to hard gates.
- Verify that local outbox and archive semantics are not represented as remote synchronization.

**Current state:** the CI contract validates the new architecture and design artifacts only; it does not certify production cloud synchronization, native shell services, performance or accessibility maturity.
