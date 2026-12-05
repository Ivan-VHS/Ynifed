# Архитектура Ynifed

## Слои

1. Domain: строгие значения эмоций и типов связей, неизменяемые записи Branch / Relation / Snapshot и исполняемые host-side проверки их инвариантов.
2. Reaper source contracts: нормативные правила домена, Pact catalog, входные предусловия, lifecycle/graph transitions, revision steps, archive bounds и effect declarations.
3. Python host adapter: CLI orchestration, runtime validation, SQLite, filesystem, Git, GPG и LSP I/O в документированных границах совместимости.
4. Persistence: SQLite schema, индексы, foreign keys, WAL, транзакции, ревизии и audit records.
5. CLI: пользовательские команды без дублирования логики хранилища.

## Contract-first mutation path

- На входной границе проверяются текстовые поля, enum vocabulary, идентификаторы, временные значения, типы вложенных записей и ожидаемая версия.
- Перед изменением графа проверяются существование обеих вершин, тип отношения, временной порядок, self-edge и достижимость, которая могла бы создать цикл.
- Lifecycle операция проверяет разрешённый переход и записывает новое состояние вместе с transition event в одной транзакции.
- Revision операция атомарно обновляет Snapshot и добавляет соответствующую запись snapshot_revisions; optimistic version mismatch отклоняется.
- EVSP decoder проверяет сигнатуру, версию, размеры, точное соответствие длины, CRC и структуру метаданных до возврата Snapshot.
- Любая ошибка внутри SQLite unit-of-work приводит к rollback.

Reaper Pact catalog находится в `src/core/pacts.rpr`. Он связывает предметные функции и задаёт канонические правила на уровне исходника. Python host adapter выполняет runtime enforcement до тех пор, пока закреплённый Reaper parser/runtime не сможет разбирать и выполнять эти модули. CI проверяет согласованность исходников и поведение Python отдельно, не смешивая эти доказательства.

## Модель данных

Snapshot имеет неизменяемый ID, текст, автора, проект, временные отметки, версию, альтернативы, связи, эмоции и строковые метаданные. Таблица snapshot_revisions сохраняет текст каждой версии. Изменение текста увеличивает version ровно на единицу и записывает новую ревизию в одной транзакции.

Branch всегда содержит непустой ID, содержание и причину отказа. Её timestamp должен находиться в пределах временной жизни родительского Snapshot и сохраняется отдельно.

Relation хранит источник, цель, тип и контекстную заметку. Типы extends и depends_on требуют, чтобы target был создан не позже source. Объединённый направленный граф этих двух типов должен оставаться ациклическим.

## Надёжность

- Включены SQLite foreign keys, WAL и synchronous=FULL.
- Составные операции записи выполняются через BEGIN IMMEDIATE.
- Эволюция текста использует optimistic version check через expected_version.
- Резервная копия создаётся штатным SQLite backup API, а не копированием активного файла базы.
- JSON строится с UTF-8; GraphML сериализуется XML-библиотекой с экранированием значений.
- EVSP v1 ограничивает каждую переменную часть 256 MiB, проверяет длину и CRC до декодирования и не принимает trailing data.

## Effect boundary

Каталог эффектов описывает реальные возможности host adapter: SQLite read/write, filesystem read/write, Git read-only, GPG sign/verify. Git inventory не модифицирует refs. Каталог не является изоляционной песочницей для произвольного Python-кода и не предоставляет сетевой capability.

## Граница Reaper

Текущий Reaper v1 использует .rpr-синтаксис и не включает parser-level struct/module или встроенный SQLite. Поэтому Reaper-модули реализуют source-level доменные контракты, а Python CLI/SQLite-код является адаптером приложения. CI проверяет наличие контрактов, относительные импорты, каноническую лексику и host-side behavior. Наличие .rpr файлов не объявляется доказательством native-компиляции всего приложения.

## Расширения v0.2

Дополнительные persistence tables обслуживают lifecycle событий, связи диапазонов исходников со слепками и hash-chain audit entries. Storage остаётся единственным владельцем SQLite connection/transactions. Алгоритмы сравнения, covenant hints, агрегированных сигналов, риск-эвристик и read-only Git inventory вынесены в ynifed.insights. EVSP бинарная сериализация отделена в ynifed.archive.

CLI orchestration находится в ynifed.cli; внешние операции Git read-only и не меняют refs. IDE integration ограничивается хранением mapping и lookup по file/line.

См. [contract-first architecture](contract_architecture.md) и [расширенные возможности](advanced_capabilities.md) для таблицы зрелости, формата EVSP, ограничений безопасности и воспроизводимых команд.

## Расширенные адаптеры v0.2

- `ynifed.lsp` реализует stdio JSON-RPC LSP `initialize/shutdown/exit` и `textDocument/hover`. Разрешены только file URI внутри workspace root; контент Markdown экранируется для безопасного отображения.
- `ynifed.insights` формирует UTC-недельный uncertainty trend, self-contained HTML dashboard и SVG-карту наблюдаемых logic changes. Текстовые и marker-based результаты остаются эвристическими.
- `Storage.sign_audit_entry` подписывает canonical SHA-256 audit entry через локальный GnuPG secret key; `verify_audit_signatures` проверяет подписи через локальную keyring. Audit signature storage добавляет SQLite schema v3.

Эти адаптеры не превращают Reaper source contracts в исполняемый Reaper runtime; host I/O остаётся в Python. См. [docs/reaper_language_design.md](reaper_language_design.md).
