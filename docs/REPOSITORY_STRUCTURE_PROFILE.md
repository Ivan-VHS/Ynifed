# Профиль структуры репозитория — Ynifed

**Общий стандарт:** [Ivan-VHS Repository Structure Standard](https://github.com/Ivan-VHS/DAK/blob/main/docs/REPOSITORY_STRUCTURE_STANDARD.md).  
**Назначение:** инженерный архив решений, язык федерации YNI, Ynifed Data Language и прототип proof compiler.

## Каноническая карта

| Область | Канонический путь | Ответственность |
|---|---|---|
| Публичный вход | README*.md, LICENSE, CONTRIBUTING.md, SECURITY.md | Область продукта, ограничения, запуск и правила изменений |
| Документация | docs/ | Спецификации языков, архитектура, пользовательские руководства и evidence |
| Decision Archive | src/ynifed/ и связанные package paths | Архив решений, SQLite persistence, lifecycle и экспорт |
| Ynifed-Core | src/ynifed_core/ | Поддерживаемая часть proof/compiler pipeline |
| Нативная федерация | native/, language/ | C11 YNI front end, parser, validator и ограниченное graph traversal |
| Data Language | database/ и соответствующие language contracts | .ynq declarations, типизированные predicates и bounded probes |
| Приложения и интерфейсы | apps/, desktop/, control-center/ | Host application surfaces и их adapters |
| Проверки | tests/ | Unit, integration, language, native и regression проверки |
| Инструменты и сайт | tools/, scripts/, site/ | Локальные validators, build helpers и статическая публикация |
| GitHub automation | .github/workflows/ | CI, native gates, publication и contract validation |

## Границы владения

- Decision Archive не является runtime языка и не заменяет compiler.
- YNI описывает репозитории и типизированные связи; его local parser/validator не означает удалённый GitHub доступ или синхронизацию.
- .ynq — отдельный storage-language alpha; он не подменяет Reaper-owned NQL.
- Ynifed-Core, YNI, архив и desktop UI имеют разные входы, тесты и зрелость. Не объединять их только потому, что они расположены в одном репозитории.

## Правила дальнейшей реорганизации

1. Сохранять отдельные домены src/, native/, language/, database/, apps/ и desktop/.
2. Любой перенос проверять по импортам, CMake/package manifests, grammar/schema, тестовым fixtures и workflow path filters.
3. Новую корневую папку сначала добавить в этот профиль и docs/README.md.
4. Не вводить второй каталог для существующего языка или архива; выбрать canonical implementation.
5. Проверять изменения с чистого clone по командам README и CI.

