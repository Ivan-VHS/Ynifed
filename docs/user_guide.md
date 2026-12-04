# Руководство пользователя

## База данных

Все команды используют SQLite. По умолчанию база находится в ./ynifed.db. Передайте --db путь или установите YNIFED_DB.

## Создание слепка

    ynifed capture "Используем хэш-таблицу" --project YnifedOS --emotion breakthrough

Разрешённые эмоции: focus, frustration, breakthrough, uncertainty, confidence, confusion, satisfaction. Опция --emotion повторяется для нескольких маркеров.

## Отвергнутая альтернатива

    ynifed branch --id <snapshot_id> --content "Бинарное дерево" --reason "Слишком сложная реализация для ранней загрузки"

Причина отказа обязательна и не может быть пустой.

## Связи

    ynifed relate <source_id> <target_id> extends --note "Следующий вариант решения"

Поддерживаемые типы: extends, depends_on, contradicts, inspired_by, replaces, parallel. Для extends и depends_on целевой слепок должен быть создан раньше или одновременно с источником. Циклы в объединённом графе этих связей отклоняются.

## Эволюция и ревизии

    ynifed evolve <snapshot_id> "Новая формулировка" --expected-version 1 --emotion confidence
    ynifed show <snapshot_id>

Содержание обновляется, версия увеличивается, а предыдущая версия остаётся в snapshot_revisions. --expected-version позволяет отклонить устаревшую запись.

## Временная шкала и экспорт

    ynifed timeline --project YnifedOS --format list
    ynifed timeline --format tree
    ynifed export --format json --output graph.json
    ynifed export --format graphml --output graph.graphml

## Резервная копия

    ynifed backup --output backups/ynifed.db

Для автоматизации используйте scripts/backup.sh; целевая БД не должна совпадать с активной базой.
