# Ynifed — Chronological Thought Graph

Ynifed сохраняет не только итог идеи, но и её историю: исходные решения, альтернативы, причины отказа, связи между состояниями и эмоциональный контекст.

## Возможности v0.1.0

- захват слепка мысли с автором, проектом и временной меткой;
- несколько эмоциональных маркеров из контролируемого набора;
- отвергнутые альтернативы с обязательной причиной;
- типизированные связи и проверка временного порядка;
- защита графа от циклов в отношениях extends и depends_on;
- временная шкала по проекту или по всей базе;
- эволюция содержания с сохранением предыдущих версий;
- экспорт JSON и GraphML;
- резервное копирование SQLite через штатный backup API.

## Быстрый запуск

Требуется Python 3.10 или новее.

    python -m venv .venv
    . .venv/bin/activate
    python -m pip install -e .
    ynifed --help

На Windows активируйте окружение командой .venv\Scripts\activate.

## Основной сценарий

    ynifed capture "Используем линейный поиск в таблице символов" --project YnifedOS --emotion uncertainty
    ynifed timeline --project YnifedOS
    ynifed branch --id <snapshot_id> --content "Бинарное дерево поиска" --reason "Слишком сложно для boot stage"
    ynifed capture "Хэш-таблица с открытой адресацией" --project YnifedOS --emotion breakthrough
    ynifed relate <new_id> <old_id> extends --note "Улучшение поиска по символам"
    ynifed evolve <snapshot_id> "Уточнённая формулировка" --emotion confidence
    ynifed export --format json --output ynifed-export.json
    ynifed export --format graphml --output ynifed-graph.graphml
    ynifed backup --output backups/ynifed.db

По умолчанию используется база ynifed.db в текущем каталоге. Путь можно задать через --db у каждой команды или переменную окружения YNIFED_DB.

## Архитектура и границы реализации

- src/ynifed/ — работающий CLI и SQLite-адаптер.
- src/core/*.rpr — Reaper-контракты предметной области: эмоции, связи, валидность слепка и правила графа.
- src/cli/*.rpr — Reaper-контракты проверки входных данных CLI.
- tests/ — unit, integration и Reaper contract tests.

Текущая нормативная грамматика Reaper — .rpr и профиль implemented-v1. В ней нет синтаксиса module/struct/fn/let, а SQLite не является встроенным API языка. Поэтому Ynifed не маскирует Python-хранилище под Reaper: SQLite слой является адаптером, а Reaper-модули закрепляют доменные контракты. CI статически проверяет наличие `.rpr` модулей, их относительные импорты, наборы эмоций и отношений, а также имена экспортируемых CLI-контрактов. Parser/interpreter execution пока не заявляется: pinned Reaper parser и reference runtime имеют ошибки реализации, описанные в docs/reaper_language_design.md.

Эта версия не заявляет о наличии полноценного native Reaper backend для приложения.

## Проверка и сборка

    scripts/build.sh

Скрипт запускает компиляцию Python-файлов, unit/integration tests, статические проверки Reaper-контрактов и CLI smoke test. Parser/interpreter execution остаётся отдельной задачей после исправления upstream Reaper.

## Команды

| Команда | Назначение |
|---|---|
| capture | создать слепок |
| branch | сохранить отвергнутую альтернативу |
| relate | связать два слепка |
| timeline | вывести список, дерево или JSON |
| evolve | изменить текст с сохранением ревизии |
| show | показать полный слепок и его ревизии |
| export | экспортировать JSON или GraphML |
| backup | создать согласованную резервную копию SQLite |

## Лицензия

MIT. См. LICENSE.
