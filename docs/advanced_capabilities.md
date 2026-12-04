# Расширенные возможности и границы реализации

**Профиль:** v0.2.0  
**Область:** решение-контекст, жизненный цикл, Git/IDE adapters, audit и экспорт.  
**Статус:** реализация внесена в feature-ветку; итоговая проверка CI должна быть привязана к commit/PR.

## 1. Семь модулей когнитивного контроля

| Модуль | Реализованное поведение | Ограничение |
|---|---|---|
| Covenant engine | Проверяет наличие точной связи diff → Snapshot ID и выводит лексические подсказки по ключевым терминам | Не доказывает смысловую эквивалентность; вывод advisory, автоматическая блокировка merge и публикация review-комментариев не включены |
| Temporal diff | Сравнивает текстовые последовательности, маркеры состояния и явную связь `contradicts` | Это детерминированная эвристика, не NLP/semantic model |
| Ghost branches | Читает локальные Git refs, дату последнего коммита и trailer `Ynifed-Snapshot-ID`; исключает текущую checkout-ветку и явно перечисленные protected branches; показывает кандидатов | Только read-only; удаление веток не выполняется |
| Project signals | Агрегирует количества и доли маркеров, включая разбивку frustration по `metadata.module` | Не измеряет здоровье команды, выгорание, продуктивность или состояние отдельного человека |
| Decision audit | Сохраняет канонический JSON-снимок, SHA-256 digest и append-only hash-chain; проверяет цепочку | Не создаёт GPG-подписи, внешнюю временную метку или юридическое доказательство; владелец БД может переписать всю цепочку |
| IDE context | Хранит repo-relative диапазон файла/строк и возвращает связанные Snapshot для hover/lookup | Это storage/API primitive, не полноценный VS Code/JetBrains extension и не LSP server |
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
# Зафиксировать жизненный цикл
ynifed status <snapshot_id> abandoned --reason "replaced after review"

# Привязать решение к диапазону исходника
ynifed context-bind <snapshot_id> src/core/allocator.rpr 40 88
ynifed context-at src/core/allocator.rpr 52

# Сравнить эволюцию решения
ynifed logic-diff <old_snapshot_id> <new_snapshot_id>

# Advisory-проверка diff и явной ссылки на слепок
ynifed covenant-check <snapshot_id> \
  --diff change.patch --linked-snapshot-id <snapshot_id>

# Read-only список устаревших/оставленных веток
ynifed ghost-branches --repo . --stale-days 90 \
  --protected-branch main --protected-branch release

# Агрегированные маркеры и эвристическая оценка решения
ynifed signals --project DAK
ynifed risk <snapshot_id>

# Аудит цепочки
ynifed audit seal <snapshot_id>
ynifed audit seal-all --project DAK
ynifed audit verify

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

Полезная нагрузка содержит UTF-8 content и канонический JSON оставшихся полей. Ограничения v1: до 256 MiB для каждой части; ID — до 32 ASCII-байт. CRC32 предназначен для обнаружения случайного повреждения, а не для аутентификации. Поле ID не допускает NUL. Запись файла выполняется через временный файл и атомарную замену.

Исходная запись `0xEV504150` не является корректной hex-константой; фактическая сигнатура формата — четыре ASCII-байта `EVSP`.

## 5. Persistence и migration

SQLite schema version 2 создаёт дополнительные таблицы:

- `snapshot_status_events`;
- `snapshot_contexts`;
- `audit_entries`.

Создание таблиц идемпотентно через `CREATE TABLE IF NOT EXISTS`; миграция v2 добавляет только новые таблицы и индексы и не переписывает существующие snapshot/revision данные. SQLite WAL, `synchronous=FULL`, foreign keys и транзакционный write path сохраняются.

## 6. Безопасность и эксплуатационные границы

- Git scan использует аргументный список subprocess, не shell-строку; исключает текущую checkout-ветку и переданные через --protected-branch ветки; никакие команды записи в Git не выполняются. Связь с решением задаётся commit trailer `Ynifed-Snapshot-ID: <32-hex-id>`.
- Пути IDE context — относительные к корню репозитория; абсолютные пути и компоненты `..` отклоняются при записи.
- Covenant matching — текстовая подсказка, не security boundary и не мердж-политика.
- SHA-256 hash chain без внешнего якоря/подписи защищает от незаметного изменения отдельных записей только при сохранении доверенного head hash.
- Project signals возвращают агрегаты; запрещено трактовать их как психологическую оценку человека или команды.
- Risk index объясняется факторами и method id; его нельзя отображать как калиброванную вероятность.
- Полноценный LSP transport, GitHub App/Checks, GPG signing, ML model training/inference и автоматическое удаление веток остаются отдельными интеграционными проектами.

## 7. Verification

Новая проверка покрывает round-trip EVSP, повреждённые архивы, lifecycle transitions, диапазоны IDE context, audit tampering, детерминированные insight reports, read-only Git scan, CLI flow и Reaper domain contracts.

Команда локальной проверки:

```bash
scripts/build.sh
```

Утверждение `verified` допустимо только после успешного выполнения этой проверки в CI на конкретном commit.
