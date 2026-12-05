# Расширенные возможности и границы реализации

**Профиль:** v0.2.0  
**Область:** решение-контекст, жизненный цикл, Git/IDE adapters, audit и экспорт.  
**Статус:** реализация внесена в feature-ветку; итоговая проверка CI должна быть привязана к commit/PR.

## 1. Семь модулей когнитивного контроля

| Модуль | Реализованное поведение | Ограничение |
|---|---|---|
| Covenant engine | Проверяет точную связь diff → Snapshot ID и выдаёт лексические подсказки по ключевым терминам | Не доказывает смысловую эквивалентность; вывод advisory, автоматическая блокировка merge и публикация review-комментариев не включены |
| Temporal diff | Сравнивает текстовые последовательности, маркеры состояния и явную связь `contradicts`; экспортирует SVG-карту наблюдаемых изменений | Детерминированная лексическая эвристика, не NLP/semantic model |
| Ghost branches | Читает локальные Git refs, дату последнего коммита и trailer `Ynifed-Snapshot-ID`; защищает текущую, `main` и `master` ветки и позволяет добавить protected branches | Только read-only; удаление веток не выполняется |
| Project signals | Агрегирует маркеры, доли, недельный UTC uncertainty trend и frustration по `metadata.module`; строит автономный HTML-отчёт | Не измеряет здоровье команды, выгорание, продуктивность или состояние отдельного человека |
| Decision audit | SHA-256 hash-chain, проверка целостности и опциональные GPG detached signatures для отдельных записей | Не даёт внешнюю временную метку или юридическое доказательство; GPG зависит от локального ключа/доверенной keyring |
| IDE context | Хранит repo-relative диапазоны file/line и предоставляет stdio LSP `textDocument/hover` | Это LSP server primitive для подключения редактора, не готовый marketplace extension для VS Code/JetBrains |
| Architecture risk | Выдаёт воспроизводимый индекс по заданным правилам и объясняет факторы | Не ML-модель; индекс не является вероятностью отказа и не должен использоваться как автоматический gate |

## 2. Lifecycle

Допустимые состояния: `proposed`, `active`, `accepted`, `abandoned`, `superseded`.

Разрешённые переходы:

- `proposed → active | abandoned`
- `active → accepted | abandoned | superseded`
- `accepted → superseded`
- `abandoned → active | superseded`
- `superseded` — конечное состояние

Каждый переход сохраняется в `snapshot_status_events` с причиной и временной меткой. Состояние лежит в `metadata.lifecycle_status`; для старых записей без этого поля применяется совместимое значение `active`.

## 3. CLI

```bash
# Жизненный цикл
ynifed status <snapshot_id> active --reason "implementation started"
ynifed status <snapshot_id> accepted --reason "review completed"

# IDE context mapping и запуск LSP stdio server
ynifed context-bind <snapshot_id> src/core/allocator.rpr 40 88
ynifed context-at src/core/allocator.rpr 52
ynifed ide-server --root . --db ./ynifed.db

# Сравнить эволюцию решения и экспортировать SVG-карту
ynifed logic-diff <old_snapshot_id> <new_snapshot_id> --format svg --output evolution.svg

# Advisory-проверка diff и явной ссылки на слепок
ynifed covenant-check <snapshot_id> \
  --diff change.patch --linked-snapshot-id <snapshot_id>

# Read-only список устаревших/оставленных веток
ynifed ghost-branches --repo . --stale-days 90 \
  --protected-branch release

# Агрегированные сигналы: JSON или HTML dashboard
ynifed signals --project DAK
ynifed signals --project DAK --format html --output decision-signals.html
ynifed risk <snapshot_id>

# Audit chain и необязательная подпись GPG
ynifed audit seal <snapshot_id>
ynifed audit seal-all --project DAK
ynifed audit sign <snapshot_id> --key-id maintainer@example.org
ynifed audit verify
ynifed audit verify-signatures

# Бинарный архив одного слепка
ynifed archive <snapshot_id> --output decision.evs
```

У каждой команды есть `--db`; по умолчанию используется `YNIFED_DB` или `./ynifed.db`.

## 4. EVSP v1

Бинарный архив использует:

- magic `EVSP`;
- версию формата `1`;
- little-endian фиксированный заголовок;
- фиксированное ASCII-поле Snapshot ID (до 32 байт);
- timestamps, размеры content/metadata, количество branches/relations;
- битовую маску эмоциональных маркеров;
- CRC32 полезной нагрузки.

Полезная нагрузка содержит UTF-8 content и канонический JSON оставшихся полей. Ограничения v1: до 256 MiB для каждой части; ID — до 32 ASCII-байт. CRC32 предназначен для обнаружения случайного повреждения, а не для аутентификации. Поле ID не допускает NUL. Запись файла выполняется через уникальный временный файл и атомарную замену. Декодер отвергает неполную или избыточную длину, неверные counts/mask и повреждённые данные до возврата Snapshot.

Исходная запись `0xEV504150` не является корректной hex-константой; фактическая сигнатура формата — четыре ASCII-байта `EVSP`.

## 5. Persistence и migration

SQLite schema version 3 создаёт дополнительные таблицы:

- `snapshot_status_events`;
- `snapshot_contexts`;
- `audit_entries`;
- `audit_signatures`.

Создание таблиц идемпотентно через `CREATE TABLE IF NOT EXISTS`; миграции v2/v3 добавляют новые таблицы и индексы и не переписывают существующие snapshot/revision данные. SQLite WAL, `synchronous=FULL`, foreign keys и транзакционный write path сохраняются.

## 6. Безопасность и эксплуатационные границы

- Git scan использует аргументный список subprocess, не shell-строку; исключает текущую checkout-ветку и `main/master`, а также пользовательские `--protected-branch`; никакие команды записи в Git не выполняются. Связь с решением задаётся commit trailer `Ynifed-Snapshot-ID: <32-hex-id>`.
- Пути IDE context — относительные к корню репозитория; абсолютные, drive-qualified пути и компоненты `..` отклоняются при записи. LSP hover принимает только локальные `file://` URI внутри заданного workspace root.
- Covenant matching — текстовая подсказка, не security boundary и не merge-политика.
- SHA-256 hash chain обнаруживает изменение payload/цепочки при наличии доверенного head hash. GPG signatures можно проверить локальной keyring; управление приватными ключами остаётся у оператора.
- Project signals возвращают агрегаты явно поставленных маркеров; это не психологическая оценка человека или команды.
- Risk index объясняется факторами и method id; его нельзя отображать как калиброванную вероятность.
- Полноценная GitHub App/Checks-интеграция, обученная ML-модель, внешняя доверенная timestamp authority и готовые marketplace extensions остаются отдельными интеграционными проектами.

## 7. Verification

Проверка покрывает EVSP round-trip и повреждения, lifecycle и миграции, IDE mapping и LSP hover/stdio, audit tampering и GPG-signature flow, временные сигналы, HTML/SVG экспорты, read-only Git scan, CLI и статические Reaper contracts.

Команда локальной проверки:

```bash
scripts/build.sh
```

CI статически проверяет Reaper source contracts; он не утверждает выполнение Reaper parser/runtime. Детали — в `docs/reaper_language_design.md`.

## 8. Contract-first boundary guarantees

Центральный каталог `src/core/pacts.rpr` группирует входные предусловия, инварианты Snapshot, обязательный шаг ревизии, lifecycle/graph transitions, resource budgets, EVSP bounds и допустимые host effects. Профильные Reaper-модули остаются владельцами своих канонических enum и доменных правил.

Python host adapter выполняет реальные проверки вложенных Branch/Relation/Snapshot records, целочисленных timestamp/version, metadata shape и временных границ Branch. SQLite schema и транзакции остаются последним persistence barrier; EVSP decoder проверяет целостность до возврата восстановленного объекта.

Каталог эффектов перечисляет только используемые возможности: SQLite read/write, filesystem read/write, Git read-only, GPG sign/verify. Это документируемая capability boundary, а не песочница, блокирующая произвольный Python или сторонние библиотеки. Для Git по-прежнему разрешён только read-only inventory.

**Статус доказательности:** Python поведение покрывается исполняемыми тестами. Reaper Pacts покрываются source/inventory/import/export checks и fixture, но пока не исполняются upstream runtime. Ни один такой source-level check не является математическим доказательством или native Reaper execution.
