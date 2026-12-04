# Архитектура Ynifed 1.0.0

## Назначение

Ynifed представляет инженерные решения как хронологический граф слепков. Каждая запись сохраняет состояние идеи, автора, проект, время, версию, альтернативы, связи и добровольный контекст.

## Слои приложения

1. Domain (src/ynifed/domain.py): неизменяемые Snapshot, Branch, Relation; контролируемые эмоции; временные и структурные инварианты.
2. Reaper contracts (src/core, src/cli, src/storage, src/visualization, src/integrations): исполняемые правила языка Reaper v1 для домена, форматов и границ интеграций.
3. SQLite adapter (src/ynifed/storage.py): транзакционное хранение, индексы, foreign keys, WAL, synchronous=FULL, ревизии, миграции и backup API.
4. Interchange backends (src/ynifed/backends.py): Protocol контракта backend и JSON graph reader/writer. JSON — portable interchange/archive format, а SQLite остаётся рабочим multi-operation backend.
5. CLI (src/ynifed/cli.py): пользовательские команды поверх domain, storage, visualization и integration modules.
6. Visualization (src/ynifed/visualization.py, src/ynifed/temporal_diff.py): SVG graph, searchable offline HTML, temporal diff.
7. Integrations: safe subprocess Git adapter, read-only LSP hover provider, GitHub Actions pact gate (при явной конфигурации).

## Модель данных

Snapshot содержит immutable ID, content, author, project_context, timestamps, monotonic version, branches, outgoing relations, emotional markers и string metadata. snapshot_revisions хранит content каждой версии. Branch всегда имеет непустую причину отказа. Relation ссылается на существующий target; extends и depends_on ограничиваются временным порядком и ацикличностью совместного подграфа.

Времена хранятся как Unix microseconds UTC. ID создаются на основе случайного UUID, а не MD5 содержимого: повторный захват идентичной мысли создаёт отдельное событие истории.

## Схема SQLite и миграции

- Версия 1: snapshots, emotions, branches, relations, snapshot_revisions и индексы.
- Версия 2: git_commit_bindings и индекс по commit hash.
- schema_migrations хранит применённые версии и timestamp.
- Составные изменения выполняются через BEGIN IMMEDIATE.
- Эволюция текста использует expected_version для optimistic concurrency.
- Backup использует штатный SQLite online backup API и проверку integrity_check.

## JSON / GraphML / SVG / HTML

JSON schema: ynifed.graph/v1. JSON backend выполняет atomic write через временный файл и os.replace; он не заявлен как конкурентное многопользовательское хранилище. GraphML сериализуется XML-библиотекой с экранированием значений. SVG отображает слепки и направленные связи. HTML viewer работает без сторонних сетевых зависимостей и поддерживает фильтрацию записей.

## Git integration

Git команды выполняются subprocess.run с массивом аргументов, без shell interpolation. Слепок привязывается к полному commit hash через таблицу git_commit_bindings и metadata. Commit history read-only. Ghost branch detector только перечисляет локальные/опционально remote refs, проверяет возраст и связанные abandoned snapshots; удаления не выполняет.

## Cognitive modules

- Pact: проверяет только явно указанные required_concepts; без критериев выдаёт advisory warning. Это не semantic code review.
- Temporal diff: Jaccard similarity по нормализованным словам плюс emotion markers; не NLP/embedding model.
- Analytics: агрегирует добровольные markers по проекту, неделям и metadata.module; не диагностирует людей.
- Audit: append-only HMAC-SHA256 ledger и hash chain. HMAC требует shared secret и не обеспечивает public-key non-repudiation.
- IDE: LSP initialize/hover/shutdown/exit, metadata mappings file/line; server read-only.
- Risk: прозрачные взвешенные сигналы, score 0..1; не ML, не калиброванная вероятность.

## Граница Reaper

Текущая реализованная грамматика Reaper v1 не включает parser-level module/struct/fn/let и встроенный SQLite host API. Поэтому Python/SQLite — реальный backend приложения, а .rpr файлы — исполняемые доменные и интеграционные контракты. Наличие Reaper контрактов не является заявлением о native self-hosted приложении.

## Безопасность и приватность

- Git refs не изменяются ghost detector'ом.
- HTML экспорт экранирует пользовательские тексты.
- LSP предоставляет только read-only hover.
- HMAC ключ не сохраняется в базе; его следует хранить отдельно от файла SQLite.
- Project analytics не предназначен для индивидуальной оценки людей.
- GitHub workflow для Pact требует явного YNIFED_DB_BASE64 secret; без него PR gate должен быть пропущен, а не притворяться успешным.
