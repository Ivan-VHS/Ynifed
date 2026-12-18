## Практическое руководство по реорганизации

Полная практическая редакция (38 706 символов): [REPOSITORY_TREE_IMPLEMENTATION_GUIDE_RU.md](REPOSITORY_TREE_IMPLEMENTATION_GUIDE_RU.md). Нормативным источником экосистемы остаётся [стандарт DAK](https://github.com/Ivan-VHS/DAK/blob/main/docs/REPOSITORY_STRUCTURE_STANDARD.md); этот документ — руководство по действиям и безопасной миграции.

# План реорганизации репозитория Ynifed
Дата инвентаризации: 18 декабря 2026 года
Нормативная основа: docs/REPOSITORY_STRUCTURE_PROFILE.md и общий стандарт Ivan-VHS.

## 1. Снимок дерева

Recursive Git tree содержит 293 записи и 22 отслеживаемых файла в корне. Крупные области: native/ (58), src/ (51), docs/ (36), examples/ (30), tests/ (11), а также apps/, assets/, control-center/, database/, design-system/, desktop/, federation/, integrations/, language/, scripts/, site/ и tools/.

На корне находятся CMakeLists.txt и pyproject.toml, несколько локализованных README/GETTING_STARTED/FAQ. Эти manifests и root docs не перемещать только ради уменьшения счётчика файлов. Отсутствуют .editorconfig и .gitattributes; они добавляются этим PR. .gitignore уже существует и сохраняется без перезаписи.

## 2. Целевые границы

- apps/ и desktop/ — пользовательские приложения и desktop composition.
- native/, src/ и language/ — разные уровни нативной реализации и языковой инфраструктуры; сначала описать зависимости, затем рассматривать консолидацию.
- database/ и control-center/ — данные, control plane и их договоры.
- integrations/ и federation/ — межкомпонентные и межрепозиторные границы.
- design-system/ и assets/ — токены, дизайн-артефакты и исходные визуальные ресурсы.
- docs/ и site/ — технический корпус и опубликованный портал.
- tests/ и examples/ — верификация и исполняемые примеры.

Не создавать второй универсальный src/core или packages/ без выявленной модульной причины.

## 3. Приоритетные действия

1. Составить карту CMake targets и существующих native/src/language boundaries.
2. Проверить pyproject scripts и любые вспомогательные Python entrypoints на фактическое использование.
3. Проверить database/control-center schemas, migrations, manifests и integration consumers.
4. Сопоставить tests/ и examples/ с публичными контрактами.
5. Проверить относительные ссылки между localized README, docs/ и site/.
6. Сверить все изменения с workflows и control-plane contracts.

## 4. Очередность миграции

- Волна A: описать второй уровень каталогов и точки входа, не меняя пути.
- Волна B: определить владельцев и направленность зависимостей между apps, native, src, language и control-center.
- Волна C: выбрать один домен для точечного перемещения; использовать git mv.
- Волна D: синхронно обновить CMake, pyproject, scripts, docs, tests, workflows и package metadata.
- Волна E: выполнить native build, tests, schema checks, localized link checks и clean-clone validation.

## 5. Текущий PR

Добавляет этот REORG_PLAN.md, локальный docs/REPOSITORY_STRUCTURE_PROFILE.md, read-only layout audit и workflow, а также отсутствующие .editorconfig и .gitattributes. Существующий .gitignore, root manifests, исходники и каталоги не перезаписываются и не перемещаются.

## 6. Критерии готовности

- [ ] Профиль соответствует реальным tracked paths.
- [ ] CMake и pyproject entrypoints остаются работоспособными.
- [ ] Native/src/language/app domains имеют явные границы.
- [ ] Data/control-plane schemas проверяются потребителями.
- [ ] Все относительные ссылки и CI path filters обновлены после изменений.
- [ ] Clean clone воспроизводит сборку и инструкции.
