# Ynifed — Decision Context Archive and Native Federation Contracts

<p align="center"><img src="assets/ivan-vhs-brand.svg" alt="Ivan-VHS — Ynifed" width="100%"></p>

[Ivan-VHS brand standard](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_BRAND_STANDARD_V1.md)

Ynifed is the decision-context language track and archive of the Ivan-VHS ecosystem. It preserves engineering decisions: versions of ideas, rejected alternatives, reasons for rejection, temporal relationships, lifecycle state and source-code context. The current product implements the archive and host CLI; a dedicated Ynifed grammar, parser and runtime are not yet shipped.

## Native federation language preview — YNI v1

Ynifed now includes a bounded native declarative language for the Ivan-VHS repository federation:

- `.yni` source describes repository identities, directed links, interface IDs, maturity, typed contracts, allowed effects and read-only impact traces;
- a C11 front end provides a lexer, parser, semantic validator and shortest-path graph tracer;
- the canonical fixture models six repositories, all 30 directed non-self pairs, 15 explicit non-empty-link contracts and three read-only penetration traces;
- `penetration` means graph reachability / change-impact tracing only: it does not access repositories, authenticate, load peer code or modify remote state;
- the resource profile declares a maximum bundle envelope of 524,288,000 bytes (500 MiB); the YNI source manifest itself is capped at 8 MiB.

Build and verify the native language from the repository root:

    make -C native test
    native/build/ynifed-native validate language/examples/ivan-vhs-federation.yni
    native/build/ynifed-native trace language/examples/ivan-vhs-federation.yni dak pytyliki 2

The declared 500 MiB envelope is a limit, not a claim that a 500 MiB archive was produced. Binary bundle packing, chunked/streaming import/export and a 500 MiB round-trip are not implemented in this preview. The existing decision archive and storage adapters remain intact; this change does not claim that the legacy application storage layer has migrated to C.

The language is deliberately domain-specific, not a general-purpose fifth language in the four-language Reaper/Pytyliki/OPLAG/Ventu federation. It records cross-repository contracts without merging project grammars, runtimes or ownership.

## Визуальный макет Decision Archive

<p align="center"><img src="assets/readme/screenshots/workbench-preview.jpg" alt="Ynifed decision context archive design preview showing decision timeline and temporal graph" width="100%"></p>

<sub>Визуальный концепт интерфейса. Элементы временной шкалы, решения, связи и числовые значения на макете иллюстративны и не являются записями из репозитория или источником истины.</sub>

## Возможности v0.2.0

- Context Snapshot с автором, проектом, временными отметками, ревизиями, альтернативами, отношениями и metadata;
- управляемый lifecycle: proposed, active, accepted, abandoned, superseded;
- Temporal Graph с проверкой типа/временного порядка связей и защитой от циклов;
- временная шкала, JSON и GraphML экспорт; SVG-карта эволюции логики;
- EVSP v1 — атомарный бинарный архив с CRC32;
- SQLite schema v3, WAL, synchronous=FULL и согласованные резервные копии;
- Covenant review — проверка связи diff с Snapshot ID и лексические advisory-подсказки;
- Temporal diff — воспроизводимый лексический и marker-based анализ эволюции идеи;
- read-only Git ghost-branch inventory;
- агрегированные project signals, недельный uncertainty trend и автономный HTML dashboard;
- прозрачный rule-based architecture risk index;
- SHA-256 append-only audit chain с проверкой целостности и опциональными GPG detached signatures;
- LSP stdio endpoint с textDocument/hover по привязкам file/line к Snapshot;
- централизованный Reaper Pact catalog: предусловия, инварианты, переходы версий и lifecycle, ограничения архива и декларации host effects;
- строгая Python-проверка доменных записей на runtime-границе и регрессионные тесты соответствия с исходными контрактами.

Точные ограничения перечислены в [advanced capabilities](docs/advanced_capabilities.md), [contract-first architecture](docs/contract_architecture.md), [YNI language specification](docs/yni_language_v1.md) и [native federation architecture](docs/native_federation_architecture.md).

## Быстрый запуск legacy archive adapter

Требуется Python 3.10 или новее.

    python -m venv .venv
    . .venv/bin/activate
    python -m pip install -e .
    ynifed --help

На Windows активируйте окружение командой .venv\Scripts\activate.

## Основной сценарий

    ynifed capture "Use a bounded allocator" --project DAK --emotion uncertainty
    ynifed timeline --project DAK
    ynifed branch --id <snapshot_id> --content "Alternative allocator" --reason "Exceeds boot memory budget"
    ynifed capture "Use a fixed-size arena" --project DAK --emotion breakthrough
    ynifed relate <new_id> <old_id> extends --note "Reduced allocation overhead"
    ynifed evolve <snapshot_id> "Refined arena design" --emotion confidence
    ynifed status <snapshot_id> active --reason "Implementation started"
    ynifed status <snapshot_id> accepted --reason "Benchmarks and review passed"
    ynifed context-bind <snapshot_id> src/core/allocator.rpr 40 88
    ynifed context-at src/core/allocator.rpr 52
    ynifed archive <snapshot_id> --output decision.evs
    ynifed audit seal-all --project DAK
    ynifed audit verify

По умолчанию используется база ynifed.db в текущем каталоге. Путь можно задать через --db у каждой команды или переменную окружения YNIFED_DB.

## Contract-first модель

Каждая доменная граница Ynifed описывается как Pact: предусловия вызывающей стороны, инварианты состояния, допустимые эффекты и ресурсные пределы. Reaper Pact catalog находится в \`src/core/pacts.rpr\`; предметные правила остаются в профильных Reaper-модулях. Python/SQLite adapter выполняет реальные runtime-проверки существующего archive application, поскольку Reaper parser/runtime пока не подтверждены для исполнения этих файлов.

YNI is a separate declarative surface for cross-repository topology and contracts. Its C11 validator executes only parsing, validation and local graph traversal over the manifest. It does not execute Reaper \`.rpr\` files or peer repository code.

## Архитектура и границы реализации

- \`src/ynifed/\` — existing host-side CLI, subject-matter insight algorithms and SQLite compatibility adapter;
- \`src/core/\`, \`src/analysis/\`, \`src/analytics/\`, \`src/integrations/\`, \`src/maintenance/\` and \`src/security/\` — Reaper source contracts for the existing archive domain;
- \`language/\` — YNI declarative federation manifests;
- \`native/\` — C11 YNI lexer/parser, validator, graph tracer and tests;
- \`src/ynifed/archive.py\` — existing EVSP binary format;
- \`tests/\` — legacy adapter tests and Reaper contract fixtures.

The YNI language does not replace Reaper, Pytyliki, OPLAG/OPL, Ventu or DAK. Each peer remains owner of its own source, build, runtime, release cadence and local contract evidence.

## Проверка и сборка

    scripts/build.sh
    make -C native test

The first command verifies the existing archive adapter. The second compiles the native C11 language front end with warnings-as-errors and runs positive, negative, resource-boundary, matrix-completeness, maturity/effect and read-only trace checks. Reaper \`.rpr\` parser/runtime execution is not claimed by the static contract tests.

## Лицензия

MIT. См. LICENSE.

## Mora workbench

Ynifed now publishes a specified, panel-only integration contract for the Mora desktop. The planned panel presents decision snapshots, alternatives, temporal relationships, source context and audit evidence. State-changing actions remain Ynifed-owned and require explicit user confirmation; Git inventory remains read-only.

See [Mora integration](integrations/mora/README.md) and the [machine-readable workbench contract](integrations/mora/workbench.v1.json).

## Ecosystem mesh

This repository participates in the reciprocal [Ivan-VHS eight-repository mesh](docs/IVAN_VHS_EIGHT_REPOSITORY_MESH_V1.md). The local peer profile defines its exports, imports and boundaries; runtime integration is claimed only after pair-level verification.
