# Technical debt register — Ynifed

Snapshot: 2026-12-13 UTC. This is an evidence-backed working register, not a claim that the entire codebase has been semantically audited.

## P0 — critical

None confirmed by the evidence gathered in this pass. This is not a guarantee that no P0 exists outside the inspected files and CI runs.

## P1 — blocking

- [P1 #90](https://github.com/Ivan-VHS/Ynifed/issues/90) — replace empty ruleset with enforced main-branch PR/review/required checks.

## P2 — important

- Add SECURITY.md for private reporting and local data boundaries in this audit PR.
- Map distinct Python archive, C11 manifest language, .ynq alpha, Reaper-owned Nexus/query and Ynifed-Core boundaries.

## P3 — maintenance / polish

Not classified yet. Defer P3 assignment until file ownership, canonical documents, dependency graphs and active code paths are reviewed; avoid generating cosmetic issues without evidence.

## Evidence boundary

The sampled PR checks were 6/6 successful; no P0 is confirmed. P3 polish awaits semantic review.

Every item needs an owner, acceptance criteria and a test or review artifact before closure.
