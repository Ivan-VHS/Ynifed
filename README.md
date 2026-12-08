# Ynifed — decision archive and native declarative repository federation

> A decision-context archive and C11 federation language for preserving engineering choices, typed repository relationships and read-only change-impact traces.

[![CI](https://github.com/Ivan-VHS/Ynifed/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/Ynifed/actions/workflows/ci.yml)
[![Native C11 hardening](https://github.com/Ivan-VHS/Ynifed/actions/workflows/native-c11-hardening.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/Ynifed/actions/workflows/native-c11-hardening.yml)
[![Native C function access](https://github.com/Ivan-VHS/Ynifed/actions/workflows/function-access-c.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/Ynifed/actions/workflows/function-access-c.yml)

Ynifed preserves engineering decisions—context snapshots, alternatives, rationale, lifecycle state, temporal relationships and source-code links—in a versioned archive. It also contains **YNI v1**, a bounded C11 declarative language for describing repository identities, typed links and read-only graph reachability without loading peer code or changing remote repositories.

<p align="center"><img src="assets/readme/screenshots/workbench-preview.svg" alt="Ynifed Decision Archive concept showing decision timeline, temporal graph, alternatives and audit context" width="100%"></p>

<sub>Decision Archive interface concept. Timeline entries, project names, graph edges and numeric values in the image are illustrative, not records copied from the repository.</sub>

## Quick Start

**Requirements:** Python 3.10+ for the archive CLI; a C11 compiler and Make for YNI.

Install the Python package and inspect its commands:

~~~sh
python -m pip install -e .
ynifed --help
~~~

Build and run the native YNI validator and tests:

~~~sh
make -C native test
~~~

## What Ynifed provides

- **Decision snapshots:** capture the author, project, timestamp, revision, rationale and source context.
- **Lifecycle and alternatives:** track proposed, active, accepted, abandoned and superseded decisions.
- **Temporal graph:** validate typed relationships and ordering while detecting cycles.
- **Audit trail:** append-only SHA-256 chain with integrity verification and optional detached signatures.
- **Exports:** JSON, GraphML, temporal graph and reproducible diff views.
- **Covenant review:** connect a code diff with a decision snapshot and emit lexical advisory findings.
- **YNI federation language:** C11 lexer, parser, semantic validator and shortest-path graph tracer for repository manifests.

## Usage

Capture and inspect a decision:

~~~sh
ynifed capture "Use a bounded allocator" --project DAK --emotion uncertainty
ynifed timeline --project DAK
ynifed audit verify
~~~

Validate the canonical federation manifest and trace a read-only path:

~~~sh
native/build/ynifed-native validate language/examples/ivan-vhs-federation.yni
native/build/ynifed-native trace language/examples/ivan-vhs-federation.yni dak pytyliki 2
~~~

The term penetration in YNI refers to graph reachability and change-impact tracing only. It does not authenticate to repositories, fetch source, load peer code or mutate remote state.

## Architecture and scope

~~~text
Decision archive
  ├─ Python host CLI and SQLite compatibility adapter
  ├─ temporal graph, alternatives and audit records
  └─ versioned exports and source context

YNI federation language
  ├─ .yni manifest
  └─ C11 lexer → parser → validator → read-only graph tracer
~~~

The existing archive application and its SQLite storage adapter remain in place. Reaper .rpr source files describe domain contracts, but the Reaper parser/runtime are not yet claimed as the runtime for the archive. YNI is a separate declarative surface; it does not replace Reaper or turn Ynifed into a general-purpose programming language.

The latest checked mainline CI run on 2026-12-08 passed. The native C11 hardening and native function-access runs also passed in their latest checked executions. The live badges above track the latest mainline workflow state.

## Roadmap

- [x] Decision archive, lifecycle, temporal relationships and source context.
- [x] EVSP binary archive, SQLite persistence and append-only audit chain.
- [x] YNI C11 parser, validator and read-only graph tracer.
- [ ] Complete streaming bundle import/export and large-bundle round-trip evidence.
- [ ] Further native-language and runtime boundaries with explicit conformance.
- [ ] Broader integration with peer repositories after pair-level verification.

## Explore Ynifed

- [YNI language specification](docs/yni_language_v1.md) · [Native federation architecture](docs/native_federation_architecture.md)
- [Contract-first architecture](docs/contract_architecture.md) · [Advanced capabilities](docs/advanced_capabilities.md)
- [Reaper Pact catalog](src/core/pacts.rpr) · [Native C11 source](native/src/ynifed.c)

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) before changing archive formats, lifecycle semantics, graph validation, YNI syntax or native contracts. Keep peer repository operations read-only unless a separately reviewed integration explicitly authorizes them.

## License

Ynifed is distributed under the [MIT License](LICENSE).