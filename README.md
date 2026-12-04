# Ynifed — Chronological Thought Graph

**Ynifed** сохраняет не только итог идеи, но и историю её развития: исходные решения, отвергнутые варианты, причины отказа, связи, ревизии и контекст принятия решений.

[![CI](https://github.com/Ivan-VHS/Ynifed/actions/workflows/ci.yml/badge.svg)](https://github.com/Ivan-VHS/Ynifed/actions/workflows/ci.yml) [![Release](https://img.shields.io/github/v/release/Ivan-VHS/Ynifed)](https://github.com/Ivan-VHS/Ynifed/releases)

## Возможности 1.0.0

- неизменяемые идентификаторы слепков и сохранение истории редакций;
- отвергнутые альтернативы с обязательной причиной отказа;
- типизированные связи extends, depends_on, contradicts, inspired_by, replaces, parallel;
- проверка временного порядка и защита графа от циклов зависимостей;
- эмоциональные маркеры из контролируемого набора;
- SQLite с WAL, внешними ключами, транзакциями и резервным копированием;
- временная шкала, статистика проекта и объяснимые эвристики риска;
- JSON, GraphML, автономный HTML и SVG экспорт;
- сравнение эволюции решений, явные pact-проверки и HMAC-журнал аудита;
- read-only LSP hover provider для привязки контекста решений к диапазонам кода;
- read-only инспекция устаревших локальных Git-веток;
- Reaper .rpr контракты предметной области и CLI;
- сборка wheel/sdist и standalone-приложений для Linux, Windows и macOS.

## Установка

Требуется Python 3.10 или новее. Runtime-зависимостей сторонних пакетов нет.

Скачайте wheel из GitHub Release v1.0.0 и установите локальный файл:

    python -m pip install ./ynifed-1.0.0-py3-none-any.whl

Исходную сборку можно установить прямо из клона репозитория командой python -m pip install . Пакеты wheel и sdist, а также автономные исполняемые файлы публикуются на странице:
https://github.com/Ivan-VHS/Ynifed/releases

Для установки из исходного дерева:

    python -m venv .venv
    . .venv/bin/activate
    python -m pip install .
    ynifed --version
    ynifed --help

На Windows используйте .venv\Scripts\activate.

## Быстрый сценарий

    # Сохранить исходную идею
    ynifed capture "Используем линейный поиск в таблице символов" --project DAK --emotion uncertainty

    # Сохранить выбранное развитие
    ynifed capture "Хэш-таблица с открытой адресацией" --project DAK --emotion breakthrough

    # Связать новый слепок с исходным
    ynifed relate <new_id> <old_id> extends --note "Улучшение после профилирования"

    # Сохранить отвергнутую альтернативу
    ynifed branch --id <old_id> --content "Сбалансированное дерево" --reason "Слишком сложно для ранней стадии загрузки"

    # Посмотреть историю и построить визуальный экспорт
    ynifed timeline --project DAK --format tree
    ynifed export --format html --project DAK --output thoughts.html
    ynifed export --format svg --project DAK --output thoughts.svg
    ynifed export --format graphml --project DAK --output thoughts.graphml

Замените <new_id> и <old_id> идентификаторами, которые вернули команды capture.

## CLI

| Команда | Назначение |
|---|---|
| capture TEXT | Создать слепок; поддерживает --project, --author, --emotion и --metadata KEY=VALUE |
| branch | Добавить альтернативу с обязательной причиной отказа |
| relate SOURCE TARGET TYPE | Создать типизированную связь |
| timeline | Показать временную шкалу в list/tree/json форматах |
| evolve ID TEXT | Создать новую редакцию содержимого; есть защита --expected-version |
| show ID | Показать слепок и историю редакций |
| export | Экспортировать JSON, GraphML, HTML или SVG |
| backup --output FILE | Создать согласованную SQLite-копию |
| health | Агрегировать добровольные маркеры проекта |
| risk ID | Получить объяснимый эвристический риск |
| diff OLD NEW | Сравнить эволюцию двух решений; --svg строит визуализацию |
| pact-check ID --diff FILE | Проверить явно объявленные требования к реализации |
| audit-sign ID / audit-verify | Подписать решение и проверить HMAC-хеш-цепочку |
| ghosts | Найти неактивные локальные Git-ветки без удаления |
| lsp | Запустить read-only LSP hover transport через stdio |

Эмоции: focus, frustration, breakthrough, uncertainty, confidence, confusion, satisfaction.

Типы связей: extends, depends_on, contradicts, inspired_by, replaces, parallel.

## Хранение и целостность

По умолчанию используется ./ynifed.db; путь можно переопределить через --db PATH или YNIFED_DB. SQLite работает с WAL, synchronous=FULL, foreign_keys=ON, 15-секундным busy timeout и явными транзакциями. Для резервирования активной БД используется встроенный SQLite backup API.

Основные инварианты:

- идентификатор слепка уникален и неизменяем;
- время создания не позже времени последнего изменения;
- номер редакции начинается с 1 и растёт при evolve;
- все концы связей должны существовать;
- extends и depends_on ссылаются на не более поздние слепки и не образуют циклов;
- каждая отвергнутая ветка имеет непустую причину;
- маркеры эмоций и типы связей проходят проверку по реестрам.

## Дополнительные компоненты

Подробные примеры находятся в docs/extensions.md.

- **AuditTrail:** append-only записи с HMAC-SHA256 и цепочкой хешей. Для проверки требуется один и тот же секрет YNIFED_AUDIT_KEY длиной не менее 16 UTF-8 bytes. Это MAC с общим секретом, не цифровая подпись с открытым ключом.
- **Cognitive pact:** проверяет наличие явно заданных терминов в unified diff. Это детерминированная проверка текста, а не семантическое понимание кода.
- **Temporal diff:** использует лексическое сходство Jaccard и заявленные эмоциональные маркеры; не является embedding/NLP-анализом смысла.
- **Risk assessment:** набор прозрачных эвристик с оценкой 0..1, не обученная модель и не калиброванная вероятность.
- **Project health:** агрегирует маркеры в сохранённых записях, а не диагностирует эмоциональное состояние людей. Эти показатели нельзя использовать для индивидуальной кадровой оценки.
- **LSP:** read-only initialize, textDocument/hover, shutdown, exit. Клиентская конфигурация VS Code/JetBrains не входит в пакет.
- **Git maintenance:** только перечисляет неактивные локальные ветки; автоматическое удаление не выполняется.

## Граница Reaper и Python runtime

src/core/*.rpr и src/cli/*.rpr содержат контракты предметной области на Reaper. CI проверяет их относительные импорты, экспортируемые предикаты и соответствие контрактному набору на уровне исходников. Текущий Reaper interpreter пока не заявляется как исполняемый backend: в нём отсутствуют некоторые зарегистрированные builtins. Продуктовая SQLite/CLI часть работает на Python reference runtime; полноценный host I/O и SQLite не выдаются за встроенные возможности Reaper.

## Проверка и сборка

    python -m pip install -e .
    bash scripts/build.sh
    python -m pip install build
    python -m build

Standalone-сборка на локальной платформе:

    python -m pip install pyinstaller
    bash scripts/build_binary.sh

В GitHub Actions release pipeline собирает исполняемые файлы на соответствующих runners; бинарники не кросс-компилируются. Каждая сборка проходит smoke test ynifed --version. Релиз включает SHA-256 checksum manifest.

## Безопасность и приватность

Ynifed работает локально и сам не отправляет базу на удалённые сервисы. Слепки, HTML/JSON/GraphML-экспорты и резервные копии могут содержать приватные инженерные сведения. Перед публикацией файлов проверьте их содержимое. См. SECURITY.md.

## Лицензия

MIT. См. LICENSE.
