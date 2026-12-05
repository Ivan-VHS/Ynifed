# Ynifed — Decision Context Archive

Ynifed is the decision-context language track and archive of the Ivan-VHS ecosystem. It preserves engineering decisions: versions of ideas, rejected alternatives, reasons for rejection, temporal relationships, lifecycle state and source-code context. The current product implements the archive and host CLI; a dedicated Ynifed grammar, parser and runtime are not yet shipped.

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
- статически проверяемые Reaper-контракты для ядра и новых доменных правил.

Точные ограничения перечислены в [advanced capabilities](docs/advanced_capabilities.md).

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

## Архитектура и границы реализации

- src/ynifed/ — host-side CLI, предметные insight-алгоритмы и SQLite adapter;
- src/core/, src/analysis/, src/analytics/, src/integrations/, src/maintenance/ и src/security/ — Reaper-контракты для доменной валидации;
- src/ynifed/archive.py — EVSP binary format;
- tests/ — unit, integration, binary-format, Git adapter и Reaper contract tests.

Текущая нормативная грамматика Reaper — .rpr и профиль implemented-v1. Она не поддерживает псевдосинтаксис module/struct/fn/let, а SQLite не является встроенным API языка. Поэтому Python остаётся адаптером host I/O (SQLite, файловая система и Git), а Reaper содержит source-level контракты предметной области. Это не полноценный native Reaper backend.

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

Начните с [индекса документации](docs/README.md), [архитектуры](docs/architecture.md), [руководства](docs/user_guide.md) и [расширенных возможностей](docs/advanced_capabilities.md).

## Лицензия

MIT. См. LICENSE.
