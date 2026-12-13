# Ynifed repository engineering agreement

Ynifed owns durable decision context and a bounded declarative language for recording the Ivan-VHS inter-repository topology, typed contracts, evidence maturity and read-only impact paths. It does not merge peer source trees or replace the independent ownership of their languages and products.

## Scope and ownership

- Preserve decision snapshots, alternatives, lifecycle, temporal relations, source bindings, audit history, durable archives and reproducible exports.
- YNI (\`.yni\`) owns declarative federation manifests, directed peer links, interface IDs, contract clauses, effect declarations and read-only penetration/reachability traces.
- The YNI native front end is implemented in C11. It validates declarations and computes paths over local manifest data; it does not execute arbitrary code or perform network, GitHub, credential, device, driver or filesystem-write operations.
- A \`penetration\` is a read-only reachability/change-impact trace, never an access attempt or security exploit.
- Reaper remains the federation policy and general-purpose language authority. Its \`.rpr\` contracts remain source-level unless the pinned Reaper parser/runtime actually executes them.
- Keep existing archive/storage compatibility adapters within their documented scope. Do not add new Python product logic or expand the compatibility adapter into a general product language.

## VHS three-workstream routing (mandatory)

Use the [VHS Language Work Router v1.1](https://github.com/Ivan-VHS/Reaper/blob/main/docs/LANGUAGE_WORK_ROUTER_V1.md), its [machine-readable registry](https://github.com/Ivan-VHS/Reaper/blob/main/.vhs/language-work-router.v1.json) and this repository's `.vhs/workstream-map.v1.json` before every non-trivial cross-repository task. Validate the local map with `.vhs/workstream-map.v1.schema.json`; local scope refines the central route but never overrides canonical language ownership.

- Classify work as Language Engineering, Hardware & Native Engineering, or Domain & Integration Engineering. Ynifed's primary stream remains Domain & Integration Engineering; the YNI grammar/front end is a bounded supporting surface, not a general-purpose language-federation member.
- Reaper owns its language semantics and federation policy; Ynifed owns YNI manifest semantics and archive/domain integration.
- Pytyliki owns native hardware/system mechanisms. Use OPlague only for read-only device/driver evidence. VentuSample retains audio-domain ownership. DAK remains the OS/kernel/boot target. Kaskad relationships remain mathematical artifacts only.
- Do not move code between repositories merely to mirror workstream labels.

## Federation and contract integrity

- Keep repository IDs, directed link IDs, interface IDs, versions, transport, maturity and ownership explicit.
- An edge marked `planned`, `specified_only` or `source_pinned_only` is never treated as an installed runtime dependency.
- Every non-empty link has an explicit contract with preconditions, postconditions and an effect from the YNI v1 allowlist.
- Every absent relationship is explicit as `none / not-applicable.v1 / not_applicable` when the matrix declares completeness.
- Preserve the six-repository federation boundary and its 30 directed non-self pairs unless the canonical Reaper policy is versioned and updated first.
- Kaskad may exchange mathematical artifacts with Reaper only. No native ABI, runtime, build or hardware dependency is allowed.
- Validate duplicate IDs, duplicate ordered pairs, missing endpoints, maturity/transport mismatches, contract coverage and path bounds before accepting a manifest.

## Resource and security boundaries

- The v1 bundle metadata ceiling is 524,288,000 bytes (500 MiB); the `.yni` source manifest ceiling is 8 MiB.
- Apply checked count/depth/token bounds before publishing a parsed document. The native front end must fail closed on malformed or over-budget data.
- YNI v1 effects are limited to `read_only`, `bounded_json`, `native_ffi_opt_in`, `git_pin_read_only` and `artifact_only`, with transport/effect parity checks.
- No v1 effect grants network access, credential access, repository writes, firmware/device mutation, driver load or arbitrary command execution.
- A 500 MiB declared budget is not evidence of a built binary packer, streaming import/export or successful 500 MiB round-trip. Mark these as planned until actually implemented and tested.

- The three workstreams are Language Engineering, Hardware & Native Engineering, and Domain & Integration Engineering. Ynifed's primary implementation ownership remains Domain & Integration Engineering.
- **Ynifed is the decision-context language track** for snapshots, alternatives, lifecycle, temporal relations, context bindings, provenance and audit history. Its current repository implements the decision archive and host CLI; a dedicated Ynifed grammar/parser/runtime is not yet shipped.
- The `.rpr` source contracts in this repository are Reaper language artifacts statically checked against Reaper conventions. Reaper remains their language owner; they are not evidence of Ynifed or Reaper runtime execution.
- Keep Python limited to the documented SQLite, filesystem and Git host-I/O compatibility adapter. Do not expand it into a new canonical language runtime.
- Route broad “улучшить железо” implementation work to Pytyliki. Use OPlague/OPL only for read-only hardware/driver evidence, Oplag for cloud-oriented declarative resource modelling, and Ventu for syntax/audio-domain work. Ynifed records the decision and evidence; it does not implement hardware access.
- When asked to improve the Ynifed language, first specify a minimal decision-context grammar, temporal semantics and lifecycle rules; then add parser, typed model and conformance only as separately verifiable stages.
- Preserve snapshot identity, lifecycle, temporal relation constraints, WAL/backup behavior, archive versions, provenance and audit-chain continuity. Do not mass-move source files to mirror workstream labels.
## Data integrity and lifecycle

- Validate snapshot IDs, relation kinds, lifecycle transitions, timestamps, temporal order and graph-cycle policy before mutation.
- Rejected transitions must not partially alter snapshots or relationships.
- Preserve transaction/WAL behavior, consistent backups, archive versioning and audit-chain continuity. Test interruption/reopen/recovery, malformed archives, tampered records and repeated exports.
- EVSP imports must validate magic/version, lengths, CRC, bounds and trailing-data policy before publishing any restored state.
- Keep hashes, optional signatures and trusted timestamps distinct.

## Engineering and verification

- Public C APIs define ownership, capacities, bounds, error behavior and deterministic output.
- Add positive, negative, malformed-input, boundary, duplicate, graph-reachability and failure-path tests for changed behavior.
- Compile the YNI front end as C11 with \`-Wall -Wextra -Wpedantic -Werror\` and run \`make -C native test\`.
- Keep Reaper source checks, YNI native tests and existing archive adapter tests as separate evidence classes.
- Record exact commands and results. A successful native manifest check does not prove remote peer behavior or a peer runtime integration.
- Preserve snapshot identity, lifecycle, temporal relation constraints, WAL/backup behavior, archive versions and audit-chain continuity.

## Change control

Use focused feature branches and pull requests. Do not merge, publish releases, change branch protection or perform risky hardware/firmware actions without the applicable authorization. No source tree is copied or flattened to simulate integration.

Use the [VHS AutoForge Ecosystem Hardening Standard](https://github.com/Ivan-VHS/Reaper/blob/main/docs/AUTOFORGE_ECOSYSTEM_HARDENING_V1.md) as the cross-repository adoption map. Apply the Ynifed section only. Treat its criteria as acceptance gates, not feature claims.


## Every user message is a repository implementation task (mandatory)

Treat every incoming user message that expresses a requirement, correction, defect, feature, product decision, UX direction, or engineering feedback as work to be reflected in the relevant authoritative repository during the same task. Do not stop at acknowledgement, analysis, architecture commentary, a roadmap, or a proposed patch in chat.

- Convert feature requests into executable source and regression tests.
- Convert bug reports into reproduction, a regression test, a root-cause fix, and verification.
- Convert architecture and product decisions into enforceable contracts, implementation, and tests.
- Convert explanation/status requests into repository-side diagnostics, queries, validation or reporting code where a useful executable result is warranted.
- Keep documentation/configuration/CI tasks grounded in working scripts, schemas, tests or workflows. Never add decorative stubs merely to force a code change.
- Select the repository and module from the request and this repository's ownership boundaries. Preserve public APIs, ABI, formats, licenses, compatibility and product safety.
- Inspect before editing. Make focused, reviewable changes. Never overwrite unrelated work.
- Run the relevant checks; state exact changed files, commits/PRs, commands and real results. Never invent verification.
- If permissions, missing source or a genuine blocker prevents a repository change, provide the most useful grounded executable artifact and state the blocker explicitly. A chat-only acknowledgement is not task completion.

## Ivan-VHS portfolio identity (mandatory)

Use **Ivan-VHS** as the exact visible parent-brand wordmark on first-party repository surfaces. Use the repository's `assets/ivan-vhs-brand.svg` lockup in authored public-facing portfolio surfaces and preserve the shared near-black `#090A0C`, signal-yellow `#FFD400`, warm-white `#F5F2E9`, and muted-grey `#A6A6A6` palette where the parent signature is shown.

- Keep this product's own name, visual symbol, audience, license, scope and maturity claims primary. Ivan-VHS is the portfolio/publisher endorsement, never a product rename.
- Use the exact spelling `Ivan-VHS` in authored UI, artwork, documentation and metadata intended for people.
- Keep `Ivan-VHS` unchanged in GitHub owner names, repository URLs, clone URLs, source provenance and other machine identifiers that require the account namespace.
- Do not add third-party logos, vendor marks, promotional attribution banners, assistant/provider names, or external product branding as this project's identity. Provider interoperability, wire-format, SDK, dependency, model and service references may remain only where technically necessary and must be described neutrally and accurately.
- Do not alter third-party licenses, copyrights, upstream notices, trademarks, SDK ownership, provenance records, or copied/vendor assets.
- For visual changes, read the central [Ivan-VHS Portfolio Brand Standard v1](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_BRAND_STANDARD_V1.md), verify local asset references, and retain product-specific design tokens. The README must show the local parent lockup near the project heading and link to the standard.


## Ynifed Nexus — Reaper-only product decision (2026-12-13)

- New Ynifed Nexus application/domain/contract/query behavior requested from this date is authored in Reaper `.rpr` only. Do not add parallel Python, Rust, Go, C/C++, TypeScript or other-language product logic for this feature.
- Reaper owns its language syntax and execution semantics. Pin the Reaper revision used by CI and execute supported source through both its reference interpreter and bytecode VM before describing it as runtime-verified.
- Preserve the existing Python SQLite/archive package and C11 YNI frontend as legacy compatibility surfaces. Do not delete or rewrite them as part of a Reaper-only feature increment; migrate only after Reaper host capability and behavioral parity tests exist.
- New Reaper code must use only documented, supported builtins and explicit host effects. The current language profile has no general directory enumeration or HTTP/TLS client; never fake local/GitHub crawling or claim remote-source coverage without a tested host adapter.
- Normalized manifest intake is read-only. Store environment-variable names only; never store or emit credential values. Resource and graph traversal exhaustion must fail closed.
- Keep the database engine, event log, SQL adapter, PostgreSQL protocol, IDE and repository-host connectors marked unimplemented until their Reaper implementation and clean-checkout tests actually exist.


## User-authorized Ynifed Data Language database-only scope (2026-12-13)

- The separate .ynq profile is allowed only for the database/storage language surface: typed stored-value declarations, explicit units/currencies, record completeness, local invariant enforcement, bounded in-memory probes and source-level result explanation.
- This is not a new application-language track. The accepted Reaper-only Nexus rule above continues to own catalogue behavior, business predicates, provider/consumer contract policy, workflows, NQL plan semantics and application orchestration.
- .ynq is not Reaper NQL and must not add a parallel implementation of Nexus catalogue/query-plan behavior. Any future bridge must be a versioned storage interface consumed by Reaper, not a transfer of application ownership.
- The current C11 implementation is an executable in-memory alpha, not a durable database engine. Do not claim WAL, MVCC, persistent transactions, distributed consistency, Chronicle implementation, snapshot/replay or production readiness without separate source and recovery evidence.
- Keep the .yni federation manifest language, .ynf proof profile, Reaper .rpr modules and legacy Python archive distinct. Do not rename, merge or rewrite these surfaces as part of .ynq.

## ADP domain ownership and boundary enforcement (mandatory)

Treat `docs/REPOSITORY_BOUNDARIES_ADP_V1.md` as this repository's local ownership manifest and the [Adaptive Distillation and Domain Ownership Standard v1](https://github.com/Ivan-VHS/Reaper/blob/adp/domain-boundaries-20261213/docs/ADAPTIVE_DISTILLATION_AND_DOMAIN_OWNERSHIP_V1.md) as the cross-project authority.

- This repository owns only the artifacts listed under **Owns** in its local boundary document.
- Route every non-trivial task to exactly one primary repository. Add a secondary repository only for a named, versioned producer/consumer contract.
- The default relationship between repositories is `none`; no all-to-all dependency graph is implied.
- Do not copy peer source trees, create shadow schemas/runtimes, mutate peer databases or introduce undocumented runtime dependencies.
- Do not create generic mirrored directories or retain duplicate domain modules merely because a neighbor has them.
- When a feature belongs to another owner, route it there; implement only a thin local adapter when the contract explicitly permits it.
- Ownership transfers require the canonical policy/registry, producer-consumer contracts and affected local boundary documents to change together in a reviewed operation.
- Never claim a planned/specification-only edge is implemented. Record source revision, interface version and verification evidence for accepted cross-repository artifacts.
