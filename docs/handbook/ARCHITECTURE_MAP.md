# Архитектурная карта и владение — Ynifed

Ynifed объединяет несколько независимых компонентов, но не объединяет их execution model и владельцев.

| Компонент | Технологическая поверхность | Граница/владелец |
|---|---|---|
| Decision archive | Python + SQLite/local data | Локальный архив решений и revision history. |
| YNI federation manifest | C11 | Отдельный язык/формат декларации federation. |
| Ynifed Data Language | `.ynq` alpha | Database-only language surface; не общий application runtime. |
| Nexus layer | Reaper-owned | Приложения и query semantics принадлежат Reaper; Ynifed — интеграционный контракт. |
| Ynifed-Core | Experimental proof compiler | Прототип компилятора доказательств с явными границами зрелости. |

## Архитектурные правила
- Каждый компонент имеет собственный owner, contract, tests и status.
- Схемы и языки не наследуют зрелость друг друга.
- Nexus не дублирует Reaper-owned application/query logic.
- Интеграционный тест проверяет совместимость интерфейсов; он не доказывает, что один компонент реализует другого.
- Любой cross-component change описывает направление зависимости и исключает циклическое владение.

## Потоки
Decision input → typed archive record → local revision history.
YNI source → C11 parser/validator → manifest contract.
.ynq source → database grammar/validation surface → supported database operation.
Proof input → Ynifed-Core prototype → bounded proof result/report.