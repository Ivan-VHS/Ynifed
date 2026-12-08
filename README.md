# Ynifed — Decision Context Archive

Ynifed сохраняет не только результат работы, но и контекст инженерных решений: версии идей, отвергнутые альтернативы, причины отказа, связи между решениями, маркеры состояния и привязки к исходному коду. Цель — сделать историю решений воспроизводимой и доступной рядом с кодом.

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

Точные ограничения перечислены в [advanced capabilities](docs/advanced_capabilities.md) и [contract-first architecture](docs/contract_architecture.md).

## Быстрый запуск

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

Каждая доменная граница Ynifed описывается как Pact: предусловия вызывающей стороны, инварианты состояния, допустимые эффекты и ресурсные пределы. Нормативный каталог находится в `src/core/pacts.rpr`; предметные правила остаются в профильных Reaper-модулях. Python/SQLite adapter выполняет реальные runtime-проверки, поскольку Reaper parser/runtime пока не подтверждены для исполнения этих файлов.

Это не обещание формального доказательства и не новый native Reaper backend. Точные уровни гарантий и ограничения записаны в [contract architecture](docs/contract_architecture.md).

## Архитектура и границы реализации

- src/ynifed/ — host-side CLI, предметные insight-алгоритмы и SQLite adapter;
- src/core/, src/analysis/, src/analytics/, src/integrations/, src/maintenance/ и src/security/ — Reaper source contracts для доменной валидации;
- src/ynifed/archive.py — EVSP binary format;
- tests/ — unit, integration, binary-format, Git adapter и Reaper contract tests.

Текущая нормативная грамматика Reaper — .rpr и профиль implemented-v1. Она не поддерживает псевдосинтаксис module/struct/fn/let или новый блок `pact { ... }`, а SQLite не является встроенным API языка. Поэтому Python остаётся адаптером host I/O (SQLite, файловая система, Git и GPG), а Reaper содержит source-level контракты предметной области. Это не полноценный native Reaper backend.

Covenant и temporal diff — эвристики, не semantic proof. Ghost-branch scan не удаляет refs. Project signals — только агрегированные маркеры, не диагностика выгорания. Architecture risk — rule-based index, не ML probability. Audit chain использует SHA-256 и опциональные GPG signatures; внешнего timestamp authority нет. IDE context предоставляет LSP server для hover, но отдельного marketplace extension package пока нет.

## Проверка и сборка

    scripts/build.sh

Скрипт запускает компиляцию Python-файлов, unit/integration tests, статические проверки Reaper-контрактов и CLI smoke test. CI проверяет наличие .rpr модулей, относительные импорты, vocabulary и набор экспортируемых контрактов. Parser/interpreter execution пока не заявляется: в закреплённом upstream Reaper обнаружены ошибки parser/runtime, описанные в docs/reaper_language_design.md. Утверждение verified делается только после успешной проверки на конкретной revision.

## Команды

| Команда | Назначение |
|---|---|
| capture, branch, relate, evolve | управление слепками, альтернативами и связями |
| status | lifecycle переход решения |
| timeline, show, export | чтение временной оси и экспорт графа |
| logic-diff, covenant-check | анализ идеи, SVG-карта эволюции и связь с diff |
| ghost-branches | read-only список кандидатов на очистку |
| signals, risk | JSON/HTML агрегированные сигналы, недельный тренд и эвристика риска |
| context-bind, context-at, ide-server | связь диапазона с решением и LSP hover |
| audit | SHA-256 chain, optional GPG signing and verification |
| archive | экспорт отдельного слепка в EVSP |
| backup | согласованная резервная копия SQLite |

## Документация

Начните с [индекса документации](docs/README.md), [архитектуры](docs/architecture.md), [руководства](docs/user_guide.md), [контрактной архитектуры](docs/contract_architecture.md) и [расширенных возможностей](docs/advanced_capabilities.md).

## Лицензия

MIT. См. LICENSE.

## Mora workbench

Ynifed now publishes a specified, panel-only integration contract for the Mora desktop. The planned panel presents decision snapshots, alternatives, temporal relationships, source context and audit evidence. State-changing actions remain Ynifed-owned and require explicit user confirmation; Git inventory remains read-only.

See [Mora integration](integrations/mora/README.md) and the [machine-readable workbench contract](integrations/mora/workbench.v1.json).
