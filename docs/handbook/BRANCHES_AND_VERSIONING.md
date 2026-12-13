# Ветки и версии — Ynifed

`main` — интеграционная линия репозитория. Используй короткоживущие `feat/`, `fix/`, `docs/`, `test/`, `refactor/`, `ci/` и `release/` ветки; не вводи постоянную `develop` автоматически.

## Independent version surfaces
- Decision archive schema/version — формат локальных записей и миграций.
- YNI manifest grammar/schema — собственная версия декларативного языка.
- `.ynq` grammar/version — alpha database-only surface.
- Nexus integration contract — версионируется на стороне владельца Reaper с явным compatibility mapping.
- Ynifed-Core proof input/output schema — отдельная версия экспериментального компилятора.

Совместимые расширения сохраняют старые fixtures или сопровождаются миграцией. Изменение одного языка не меняет версию остальных без явной зависимости.

## SemVer и релизы
Для публикуемых программных артефактов используй `vMAJOR.MINOR.PATCH`. MAJOR — breaking API/schema/grammar; MINOR — совместимая функция; PATCH — исправление. Для alpha surfaces указывай pre-release статус и ограничения.

PR должен называть компонент, его owner, contract version, совместимые компоненты, миграцию, точную команду проверки и CI evidence. Теги указывают на проверенный SHA; релизные заметки перечисляют каждую surface отдельно.