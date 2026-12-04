# Расширения Ynifed

Этот документ описывает исполняемые компоненты расширенного профиля. Они используют существующий Python/SQLite adapter и Reaper contract layer; ни один из модулей не подменяет ограниченную грамматику Reaper v1 псевдосинтаксисом.

## Cognitive pact checks

Для слепка можно задать явный список обязательных концепций в строковой метадате:

    ynifed capture "Add durable state" --metadata 'required_concepts=["SQLite","WAL"]'

Проверка диффа:

    ynifed pact-check <snapshot_id> --diff changes.patch
    ynifed pact-check <snapshot_id> --diff changes.patch --deviation WAL="Deferred to migration 2"

Проверка выполняет детерминированный поиск заданных терминов в unified diff. Отсутствующая концепция без обоснования возвращает critical violation; указанное отклонение понижает его до warning. Без required_concepts результат только advisory. Это не семантический анализ реализации и не автоматическая блокировка GitHub PR.

## Temporal diff

    ynifed diff <old_snapshot_id> <new_snapshot_id>
    ynifed diff <old_snapshot_id> <new_snapshot_id> --svg evolution.svg

Показатели основываются на лексическом сходстве Jaccard и эмоциональных маркерах. Результаты объяснимы и воспроизводимы, но не являются NLP/embedding-сравнением смысла.

## Ghost branch inspection

    ynifed ghosts --repo . --inactive-days 90

Команда перечисляет локальные Git branches с последним коммитом старше порога. Она read-only: удаление веток не выполняется. Перед ручной очисткой проверьте remote branches, protection rules, незакрытые PR и референсы в слепках.

## Project analytics

    ynifed health
    ynifed health --project DAK

Отчёт агрегирует добровольные маркеры frustration, breakthrough и uncertainty, а также счётчики по metadata.module. Показатели описывают записи, а не эмоциональное/медицинское состояние человека; они не должны использоваться для индивидуальной оценки сотрудников или автоматических кадровых решений.

## Decision audit

Установите секрет окружения YNIFED_AUDIT_KEY длиной не менее 16 UTF-8 bytes. Используйте один и тот же секрет для подписи и проверки:

    ynifed audit-sign <snapshot_id> --signer developer
    ynifed audit-verify

Записи append-only защищены SQLite triggers, имеют HMAC-SHA256 и связываются хеш-цепью. HMAC — схема с общим секретом: это не GPG/public-key подпись и не юридическая non-repudiation. Потеря или компрометация секрета меняет модель доверия. Для резервного копирования храните базу и секрет раздельно.

## IDE context provider

Привяжите слепок к диапазону исходного файла при capture:

    ynifed capture "Parser invariant" --metadata code_file=/absolute/path/parser.py --metadata code_line_start=12 --metadata code_line_end=20

Запустите read-only Language Server Protocol transport:

    ynifed lsp

Он реализует initialize, textDocument/hover, shutdown и exit поверх stdio. Для VS Code/JetBrains ещё требуется клиентская конфигурация, запускающая команду ynifed lsp с тем же путём к БД. Полноценное опубликованное IDE-расширение не входит в пакет.

## Predictive risk

    ynifed risk <snapshot_id>

Оценка использует три прозрачных эвристики: uncertainty на первой версии, более пяти записей проекта за семь дней и наличие противоречащих связей. Возвращаемый risk_score — взвешенный эвристический показатель 0..1, не обученная ML-модель и не статистически калиброванная вероятность переработки.

## Ограничения интеграции GitHub

Пакет предоставляет API для pact checks, но пока не устанавливает GitHub App, не получает PR diff через webhook, не публикует review comments и не управляет merge checks самостоятельно. Для этого нужен отдельный GitHub Actions adapter с доступом к базе слепков и политикой секретов.
