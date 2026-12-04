# Руководство пользователя

## База данных

Все команды используют SQLite. По умолчанию база находится в ./ynifed.db. Передайте --db или задайте YNIFED_DB. SQLite использует WAL и synchronous=FULL; история content revisions хранится отдельно.

## Создание и изменение решений

~~~bash
ynifed capture "Keep the DAK parser deterministic" --project DAK --emotion focus
ynifed branch --id <snapshot_id> --content "Dynamic registry" --reason "Too much boot-time complexity"
ynifed evolve <snapshot_id> "Keep deterministic parsing; defer extensions" --expected-version 1
ynifed status <snapshot_id> accepted
~~~

--emotion можно указывать несколько раз. Валидные маркеры перечислены в src/ynifed/domain.py. Статус хранится в metadata и может быть active, accepted, abandoned, superseded.

## Связи и timeline

~~~bash
ynifed relate <new_id> <old_id> extends --note "Evolution rationale"
ynifed timeline --project DAK --format list
ynifed timeline --format tree
ynifed show <snapshot_id>
~~~

Для extends и depends_on target должен быть создан раньше или одновременно с source; циклы этих связей отклоняются.

## Экспорт и backup

~~~bash
ynifed export --format json --output graph.json
ynifed export --format graphml --output graph.graphml
ynifed export --format svg --output graph.svg
ynifed export --format html --output graph.html
ynifed backup --output backups/ynifed.db
~~~

JSON export использует schema ynifed.graph/v1. HTML viewer самодостаточен и умеет фильтровать snapshot cards.

## Cognitive Pact

Добавьте JSON-массив обязательных концепций:

~~~bash
ynifed capture "Persist the parser index" --metadata 'required_concepts=["SQLite","WAL"]'
ynifed pact-check <snapshot_id> --diff changes.patch
ynifed pact-check <snapshot_id> --diff changes.patch --deviation WAL="Deferred to migration 2"
~~~

Отсутствующий обязательный концепт без отклонения — critical и даёт exit code 1. Явное отклонение даёт warning. Без criteria выдаётся advisory warning.

## Temporal diff и project analytics

~~~bash
ynifed diff <old_id> <new_id> --svg evolution.svg
ynifed health --project DAK
ynifed risk <snapshot_id>
~~~

Similarity — lexical Jaccard; health — агрегация добровольных markers; risk — эвристика. Ни одна из этих команд не является диагнозом человека или обученной ML prediction.

## Git integration

~~~bash
ynifed git-bind <snapshot_id> --repo . --commit HEAD
ynifed git-log --repo . --limit 50
ynifed ghosts --repo . --inactive-days 90
ynifed ghosts --repo . --include-remote --inactive-days 90
~~~

Git commit binding сохраняется в базе, не изменяет сообщение коммита. Ghost detector read-only; решение об удалении branch остаётся за разработчиком.

## Audit trail

Установите YNIFED_AUDIT_KEY (минимум 16 UTF-8 bytes) и используйте:

~~~bash
ynifed audit-sign <snapshot_id> --signer developer
ynifed audit-verify
~~~

HMAC использует shared secret, не GPG. Не называйте этот механизм юридически значимой non-repudiation подписью. Храните ключ отдельно от базы и ограничьте доступ к нему.

## IDE / LSP

~~~bash
ynifed capture "Parser invariant" --metadata code_file=/absolute/path/parser.py --metadata code_line_start=12 --metadata code_line_end=20
ynifed lsp
~~~

VS Code extension находится в editors/vscode. LSP server доступен любому совместимому клиенту. Hover показывает контекст слепка для mapped file line; обновления и редактирование через LSP не поддерживаются.

## Reaper verification

Запустите bash scripts/build.sh. В CI используется закреплённый commit Reaper runtime и YNIFED_REQUIRE_REAPER=1; локально Reaper stage пропускается, если runtime не установлен.
