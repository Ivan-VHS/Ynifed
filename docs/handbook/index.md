# Ynifed — руководство по проекту и компонентам

![Ynifed handbook cover](assets/cover.svg)

**Назначение:** экосистема независимых инструментов для инженерного архива решений, федеративных манифестов, типизированного языка данных и экспериментальной проверки контрактов.

## Навигация
- [Учебный маршрут](LEARNING_PATH.md)
- [Карта архитектуры и владения](ARCHITECTURE_MAP.md)
- [Ветки и версионность](BRANCHES_AND_VERSIONING.md)
- [Качество и доказательства](QUALITY_AND_COMPLETION.md)
- [Дополнительные материалы](SUPPLEMENTARY_MATERIALS.md)
- [Дизайн-система](DESIGN_SYSTEM.md)

## Главные источники

- [README.md](../../README.md)
- [ARCHITECTURE.md](../../ARCHITECTURE.md)
- [GETTING_STARTED.md](../../GETTING_STARTED.md)
- [CONTRIBUTING.md](../../CONTRIBUTING.md)
- [CHANGELOG.md](../../CHANGELOG.md)
- [SECURITY.md](../../SECURITY.md)
- [AGENTS.md](../../AGENTS.md)

## Принцип работы
Начни с определения компонента и его владельца. Затем изучи конкретный контракт, fixture и тест. Не переноси ответственность одного компонента в другой только потому, что они хранятся в одном репозитории.

## Текущая граница
Python decision archive, C11 YNI federation-manifest language, database-only Ynifed Data Language (.ynq), Reaper-owned Nexus application/query layer и Ynifed-Core proof compiler — отдельные поверхности с отдельными статусами.