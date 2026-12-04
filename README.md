# Ynifed — Chronological Thought Graph

**Ynifed** сохраняет не только результат инженерного решения, но и его историю: исходные слепки, альтернативы, причины отказа, связи, ревизии, временные метки и добровольные маркеры контекста.

## Возможности 1.0.0

### Базовое ядро

- `ContextSnapshot`: неизменяемый ID, автор, проект, время создания/изменения, версия, метаданные.
- Отвергнутые альтернативы с обязательной непустой причиной.
- Контролируемые маркеры: `focus`, `frustration`, `breakthrough`, `uncertainty`, `confidence`, `confusion`, `satisfaction`.
- Связи `extends`, `depends_on`, `contradicts`, `inspired_by`, `replaces`, `parallel`; проверки временного порядка и циклов для `extends` / `depends_on`.
- История ревизий, optimistic version check, временные шкалы и статистика.
- SQLite с foreign keys, WAL, `synchronous=FULL`, транзакциями и версионированными миграциями.
- JSON interchange backend, GraphML export, согласованные SQLite backups.
- SVG graph, searchable offline HTML viewer и CLI.

### Семь когнитивных модулей

1. **Cognitive Pact** — сверка явных `required_concepts` слепка с unified diff; обоснованные отклонения.
2. **Temporal Diff** — сравнение эволюции идеи, визуальная временная шкала и SVG.
3. **Ghost Branch Detector** — поиск устаревших или помеченных как abandoned Git branches; только read-only.
4. **Project Analytics** — агрегированные добровольные маркеры, недельные тренды и модули с частыми frustration-записями.
5. **Decision Audit Trail** — append-only журнал, HMAC-SHA256 и хеш-цепь.
6. **IDE Context** — read-only LSP hover server и клиент VS Code.
7. **Predictive Architecture** — объяснимый эвристический risk score и рекомендации для Spike / architecture review.

## Быстрый запуск

Требуется Python 3.10+.

    python -m venv .venv
    . .venv/bin/activate
    python -m pip install --upgrade pip
    python -m pip install -e .
    ynifed --version
    ynifed --help

Windows PowerShell:

    py -m venv .venv
    .venv\Scripts\Activate.ps1
    py -m pip install -e .
    ynifed --help

По умолчанию база `./ynifed.db`. Путь задаётся `--db` или переменной `YNIFED_DB`.

## Основной сценарий

    ynifed capture "Keep the DAK boot parser deterministic" --project DAK --emotion uncertainty
    ynifed branch --id <snapshot_id> --content "Dynamic parser registry" --reason "Too complex for the boot path"
    ynifed capture "Defer dynamic extension loading" --project DAK --emotion breakthrough
    ynifed relate <new_snapshot_id> <old_snapshot_id> extends --note "Preserves deterministic boot behavior"
    ynifed timeline --project DAK --format tree
    ynifed evolve <snapshot_id> "Refined decision" --expected-version 1
    ynifed export --format json --output decisions.json
    ynifed export --format graphml --output decisions.graphml
    ynifed export --format svg --output decisions.svg
    ynifed export --format html --output decisions.html
    ynifed backup --output backups/ynifed.db

## Дополнительные команды

| Команда | Назначение |
|---|---|
| `status <id> abandoned` | задать жизненный статус решения |
| `git-bind <id> --repo . --commit HEAD` | привязать слепок к существующему Git commit |
| `git-log --repo .` | получить историю Git |
| `ghosts --repo . --inactive-days 90` | просмотреть кандидатов на очистку без удаления |
| `pact-check <id> --diff changes.patch` | сверить явные требования слепка с diff |
| `diff <old_id> <new_id> --svg evolution.svg` | сравнить два слепка |
| `health --project DAK` | агрегированная аналитика маркеров |
| `risk <id>` | эвристическая оценка риска |
| `audit-sign <id>` | подписать слепок общим HMAC-секретом |
| `audit-verify` | проверить подписи и целостность цепи |
| `lsp` | запустить read-only IDE hover server |

Полная инструкция: [docs/user_guide.md](docs/user_guide.md). Дополнительные модули: [docs/extensions.md](docs/extensions.md).

## Cognitive Pact

Слепок может содержать список явных требований:

    ynifed capture "Add durable storage" --metadata 'required_concepts=["SQLite","WAL"]'
    ynifed pact-check <snapshot_id> --diff changes.patch
    ynifed pact-check <snapshot_id> --diff changes.patch --deviation WAL="Deferred to migration 2"

Без `required_concepts` проверка возвращает только advisory warning. Поиск ключевых концепций в diff — детерминированная проверка критериев, а не понимание семантики произвольного кода. GitHub PR workflow можно настроить через `.github/workflows/ynifed-covenant.yml` и secret `YNIFED_DB_BASE64`.

## Audit key

Задайте общий секрет для HMAC не короче 16 UTF-8 bytes:

    export YNIFED_AUDIT_KEY="a-long-random-secret-value"
    ynifed audit-sign <snapshot_id> --signer developer
    ynifed audit-verify

HMAC требует один общий секрет у подписанта и проверяющей стороны. Это не GPG/public-key подпись и не non-repudiation. Журнал защищён от обычных UPDATE/DELETE SQLite triggers, но не от администратора, переписывающего весь файл базы. Для сильной модели доказуемости требуется внешняя подпись ключом владельца и внешнее неизменяемое хранение.

## Project Analytics и приватность

`health` агрегирует добровольные эмо-маркеры. Эти данные описывают записи проекта, а не медицинское, психологическое или трудовое состояние человека. Не используйте агрегаты для индивидуального ранжирования, кадровых решений или диагностики выгорания.

## IDE

LSP server:

    ynifed lsp --db ./ynifed.db

VS Code client находится в `editors/vscode`. Установите зависимости расширения, настройте `ynifed.pythonPath` и `ynifed.databasePath`, затем запустите команду разработчика Extension Host. LSP сервер реализует initialize, hover, shutdown и exit. Для JetBrains используйте любой LSP client с запуском `ynifed lsp`.

## Граница Reaper и backend

- `src/ynifed/` — работающий Python application adapter и SQLite backend.
- `src/core/*.rpr`, `src/cli/*.rpr`, `src/storage/*.rpr` — Reaper v1 executable contracts.
- `src/visualization/*.rpr`, `src/integrations/*.rpr` — Reaper contracts для форматов и интеграций.
- Reaper v1 пока не предоставляет parser-level `module/struct/fn/let` и встроенный SQLite host API. Поэтому проект не заявляет, что всё приложение компилируется нативно в Reaper.
- Семантическая эволюция сейчас основана на lexical Jaccard similarity и маркерах; risk score — прозрачная эвристика, а не обученная ML-модель.
- GitHub PR adapter выполняет проверку только при наличии локальной/закодированной базы слепков и явной привязки Snapshot ID. Автоматический доступ к приватным рабочим базам не подразумевается.

## Проверка

    python -m pip install -e .
    bash scripts/build.sh

Полный CI устанавливает закреплённый Reaper runtime и делает контрактную проверку обязательной. Build создаёт wheel и source distribution.

## Репозиторий

- [Архитектура](docs/architecture.md)
- [API reference](docs/api_reference.md)
- [User guide](docs/user_guide.md)
- [Extensions](docs/extensions.md)
- [Basic usage example](docs/examples/basic_usage.md)
- [DAK workflow example](docs/examples/dak_workflow.md)
- [MIT License](LICENSE)

Ruleset template: `.github/rulesets/main.json`. Его нужно импортировать/включить в настройках GitHub repository rulesets; файл в репозитории сам по себе настройки GitHub не применяет.
