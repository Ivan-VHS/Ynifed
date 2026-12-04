# Архитектура Ynifed

## Слои

1. Domain: строгие значения эмоций и типов связей, неизменяемые записи Branch / Relation / Snapshot.
2. Reaper contracts: исполняемые .rpr-правила для маркеров, временных ограничений, формы слепка и форматов CLI.
3. SQLite adapter: транзакционное хранение, схема, индексы, каскадные внешние ключи, ревизии и экспорт.
4. CLI: пользовательские команды без дублирования логики хранилища.

## Модель данных

Snapshot имеет неизменяемый ID, текст, автора, проект, временные отметки, версию, альтернативы, связи, эмоции и строковые метаданные. Таблица snapshot_revisions сохраняет текст каждой версии. Изменение текста увеличивает version и записывает новую ревизию в одной транзакции.

Branch всегда содержит непустую причину отказа. Она сохраняется отдельно и каскадно удаляется вместе со слепком.

Relation хранит источник, цель, тип и контекстную заметку. Типы extends и depends_on требуют, чтобы target был создан не позже source. Объединённый направленный граф этих двух типов должен оставаться ациклическим. Остальные типы не ограничиваются временным порядком.

## Надёжность

- Включены SQLite foreign keys, WAL и synchronous=FULL.
- Составные операции записи выполняются через BEGIN IMMEDIATE.
- Эволюция текста использует optimistic version check через expected_version.
- Резервная копия создаётся штатным SQLite backup API, а не копированием активного файла базы.
- JSON строится с UTF-8; GraphML сериализуется XML-библиотекой с экранированием значений.

## Граница Reaper

Текущий Reaper v1 использует .rpr-синтаксис и не включает parser-level struct/module или встроенный SQLite. Поэтому Reaper-модули Ynifed реализуют проверяемые контракты, а Python CLI/SQLite-код является адаптером приложения. CI запускает Reaper contract suite на закреплённой версии языка. Наличие .rpr файлов не объявляется доказательством native-компиляции всего приложения.

## Расширения v0.2

Дополнительные persistence tables обслуживают lifecycle событий, связи диапазонов исходников со слепками и hash-chain audit entries. Storage остаётся единственным владельцем SQLite connection/transactions. Алгоритмы сравнения, covenant hints, агрегированных сигналов, риск-эвристик и read-only Git inventory вынесены в ynifed.insights. EVSP бинарная сериализация отделена в ynifed.archive.

CLI orchestration находится в ynifed.cli; внешние операции Git read-only и не меняют refs. IDE integration в этой версии ограничивается хранением mapping и lookup по file/line. Covenant и architecture risk — advisory reports, не policy enforcement.

См. [расширенные возможности](advanced_capabilities.md) для таблицы зрелости, формата EVSP, ограничений безопасности и воспроизводимых команд.

## Расширенные адаптеры v0.2

- `ynifed.lsp` реализует stdio JSON-RPC LSP `initialize/shutdown/exit` и `textDocument/hover`. Разрешены только file URI внутри workspace root; контент Markdown экранируется для безопасного отображения.
- `ynifed.insights` формирует UTC-недельный uncertainty trend, self-contained HTML dashboard и SVG-карту наблюдаемых logic changes. Текстовые и marker-based результаты остаются эвристическими.
- `Storage.sign_audit_entry` подписывает canonical SHA-256 audit entry через локальный GnuPG secret key; `verify_audit_signatures` проверяет подписи через локальную keyring. Audit signature storage добавляет SQLite schema v3.

Эти адаптеры не превращают Reaper source contracts в исполняемый Reaper runtime; host I/O остаётся в Python. См. [расширенные возможности](advanced_capabilities.md).
