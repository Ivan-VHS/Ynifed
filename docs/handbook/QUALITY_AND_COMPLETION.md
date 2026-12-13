# Качество и доказуемая готовность — Ynifed

## Component-level evidence
Каждая проверка указывает component ID, contract/schema version, runtime/compiler, platform, commit SHA, точную команду, exit code и artifact/log.

| Поверхность | Проверка |
|---|---|
| Decision archive | Сериализация, optimistic revision update, история, recovery и локальное сохранение. |
| YNI | C11 parsing, validation, invalid manifest fixtures и точные diagnostics. |
| .ynq | Grammar/schema и только документированные database-only возможности. |
| Nexus | Reaper-owned interface conformance; отсутствие дублирующей реализации в Ynifed. |
| Proof compiler | Named proof cases, входы, ограничения, ожидаемый статус и ошибки. |

## Шкала 0–100
Пять областей по 20 баллов: ownership/architecture; реализации каждого компонента; independent tests/conformance; handbook/docs/UX; версии и сопровождение. Баллы выставляются покомпонентно и затем агрегируются. Нельзя дать всему репозиторию 100%, если один компонент не проверен.

## Gate для 100%
Все объявленные компоненты должны иметь owner и versioned contract; их целевые сценарии и negative cases подтверждены; cross-component boundaries не цикличны; release evidence существует для заявленных артефактов. Alpha/prototype остаётся alpha/prototype, даже если его отдельные тесты проходят.