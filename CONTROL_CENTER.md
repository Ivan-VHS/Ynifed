# Ynifed — System Control Center

**Главное приложение-навигатор:** `control-center/index.html`

Связывает локальный Decision Archive, YNI federation language, Ynifed Data Language, Nexus и ограниченный compiler prototype без смешения зон ответственности.

## Запуск

Из корня репозитория: `python -m http.server 8080 --directory control-center`

Откройте `http://localhost:8080`.

## Проверка

`python control-center/validate.py`

## Главное приложение

**Ynifed Workbench** — `desktop/ynifed_desktop.py`

Локальный desktop-интерфейс для решений, SQLite-архива и истории изменений.

## Слои проекта

### Системные приложения

- **Ynifed Nexus** — `apps/nexus/ynifed_nexus.rpr`: Reaper-приложение каталогов и NQL-планов. [partial]
- **Decision Archive CLI** — `src/ynifed/__main__.py`: Командная поверхность локального архива. [primary]
- **Ynifed Core CLI** — `src/ynifed_core/__main__.py`: Ограниченный языковой/compiler prototype. [partial]

### Вспомогательные приложения

- **Build** — `scripts/build.sh`: Сборка проекта. [tool]
- **Test** — `scripts/test.sh`: Локальные тесты. [tool]
- **Backup** — `scripts/backup.sh`: Резервное копирование данных. [tool]
- **Identity Validator** — `scripts/verify_ivhs_brand.py`: Проверка брендовой целостности. [tool]

### Системы и подсистемы

- **Decision Graph** — `src/core/graph.rpr`: Связи решений и provenance. [partial]
- **Catalog Ingest** — `src/catalog/ingest.rpr`: Ввод и нормализация каталогов. [partial]
- **NQL Query Layer** — `src/query/nql.rpr`: Ограниченная доменная форма запросов. [partial]
- **Native YNI Core** — `native/src/ynifed.c`: C11-федеративные контракты. [partial]
- **Native Database** — `native/ynifed_db/src/main.c`: Native database surface. [partial]

### Фреймворки и контракты

- **Ynifed Core** — `src/ynifed_core`: Lexer, parser и compiler prototype. [partial]
- **Database Layer** — `database`: Модель данных и примеры. [partial]
- **Workstream Map** — `.vhs/workstream-map.v1.json`: Машиночитаемая карта развития. [docs]
- **Python Package** — `pyproject.toml`: Пакет локального архива и API. [primary]

### Графика и дизайн

- **IVHS Color System** — `design-system/ivhs-color-system-v1.css`: Общие цветовые токены. [primary]
- **Ivan-VHS Brand** — `assets/ivan-vhs-brand.svg`: Общий брендовый знак. [docs]
- **Desktop Workbench** — `desktop/ynifed_desktop.py`: Пользовательская визуальная поверхность. [host]

### Остальные программные слои

- **Source Contracts** — `src/contracts`: Доменные и межслойные контракты. [partial]
- **Native Tests** — `native/tests`: Проверки C11-компонентов. [partial]
- **Integrations** — `integrations`: Ограниченные взаимодействия с соседними проектами. [partial]
- **CI Workflows** — `.github/workflows`: Сборка, conformance и quality gates. [tool]

## Definition of done

Наличие пути в каталоге не означает полной реализации. Готовность подтверждается согласованными кодом, тестами, документацией, совместимостью и CI evidence. Host-приложения, прототипы и документационные контракты маркируются отдельно.
