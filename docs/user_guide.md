# Руководство пользователя

## База данных

Все команды используют SQLite. По умолчанию база находится в ./ynifed.db. Передайте --db путь или установите YNIFED_DB. Новая схема регистрируется как migration v2; существующие слепки и ревизии сохраняются.

## Создание слепка

    ynifed capture "Use a bounded allocator" --project DAK --emotion breakthrough

Разрешённые эмоции: focus, frustration, breakthrough, uncertainty, confidence, confusion, satisfaction. Опция --emotion повторяется для нескольких маркеров. Новые слепки получают lifecycle state proposed.

## Отвергнутая альтернатива

    ynifed branch --id <snapshot_id> --content "Binary tree" --reason "Too complex for the boot stage"

Причина отказа обязательна и не может быть пустой.

## Связи

    ynifed relate <source_id> <target_id> extends --note "Next iteration"

Поддерживаемые типы: extends, depends_on, contradicts, inspired_by, replaces, parallel. Для extends и depends_on целевой слепок должен быть создан раньше или одновременно с источником. Циклы в объединённом графе этих связей отклоняются.

## Lifecycle

    ynifed status <snapshot_id> active --reason "Work started"
    ynifed status <snapshot_id> accepted --reason "Review completed"
    ynifed status <snapshot_id> abandoned --reason "Approach replaced"

Разрешённые статусы и переходы приведены в [advanced capabilities](advanced_capabilities.md). Каждое изменение сохраняет причину и временную метку.

## Эволюция и ревизии

    ynifed evolve <snapshot_id> "Refined allocator design" --expected-version 1 --emotion confidence
    ynifed show <snapshot_id>
    ynifed logic-diff <old_snapshot_id> <new_snapshot_id>

Содержание обновляется, версия увеличивается, а предыдущая версия остаётся в snapshot_revisions. --expected-version позволяет отклонить устаревшую запись. logic-diff выдаёт детерминированное сравнение текста и маркеров, но не смысловое доказательство.

## Covenant review для diff

    ynifed covenant-check <snapshot_id> --diff change.patch --linked-snapshot-id <snapshot_id>

Команда сверяет указанный ID и ищет буквальное совпадение ключевых терминов со слепком. Результат advisory; его нельзя трактовать как доказательство того, что код реализует или не реализует идею.

## Git и project signals

    ynifed ghost-branches --repo . --stale-days 90 --protected-branch main --protected-branch release
    ynifed signals --project DAK
    ynifed risk <snapshot_id>

Связь ветки с решением задаётся commit message trailer `Ynifed-Snapshot-ID: <32-hex-id>`. Git scan только читает refs и коммиты, исключает текущую checkout-ветку и ветки из --protected-branch. Он ничего не удаляет. Связанный слепок считается кандидатом, если его lifecycle state abandoned; ветка без ссылки становится кандидатом после заданного периода неактивности. Project signals показывают агрегированные счётчики; risk — rule-based индекс, а не ML или вероятность.

## IDE context mapping

    ynifed context-bind <snapshot_id> src/core/allocator.rpr 40 88
    ynifed context-at src/core/allocator.rpr 52

Путь должен быть относительным к репозиторию; диапазон строк начинается с 1. В этой версии реализован механизм привязки и lookup, но не полноценный LSP server или плагин редактора.

## Audit и EVSP архив

    ynifed audit seal <snapshot_id>
    ynifed audit seal-all --project DAK
    ynifed audit verify
    ynifed archive <snapshot_id> --output decision.evs

Audit сохраняет SHA-256 digest и hash chain полезной нагрузки. Это проверка целостности записей, но не GPG-подпись, не внешний timestamp и не юридическая сертификация. EVSP v1 использует CRC32 для обнаружения случайного повреждения; он не аутентифицирует автора архива.

## Временная шкала, экспорт и резервная копия

    ynifed timeline --project DAK --format list
    ynifed timeline --format tree
    ynifed export --format json --output graph.json
    ynifed export --format graphml --output graph.graphml
    ynifed backup --output backups/ynifed.db

Для автоматизации используйте scripts/backup.sh; целевая БД не должна совпадать с активной базой.

Дополнительные детали: [архитектура](architecture.md), [API reference](api_reference.md), [расширенные возможности](advanced_capabilities.md).
