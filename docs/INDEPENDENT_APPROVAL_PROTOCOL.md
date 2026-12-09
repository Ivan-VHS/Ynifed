# ПНО — протокол независимого одобрения Ynifed

**Версия:** 1.0.0 · **Идентификатор:** PNO-IR-1

## 1. Разделение полномочий

Автор создаёт изменение и раскрывает предположения. Автоматический контур запускает тесты, схемы, сборку и воспроизводимые проверки. Независимый рецензент отдельно проверяет указанную область и предъявляет свидетельства. Автоматический check никогда не превращается в человеческое одобрение.

## 2. Статусы

REGISTERED → AUTO_CHECKED → INDEPENDENT_REVIEW_PENDING → INDEPENDENTLY_REVIEWED → CONDITIONALLY_APPROVED / APPROVED. Отрицательные решения фиксируются как REJECTED; отозванные — REVOKED. История не удаляется.

## 3. Аттестация GitHub Review

Каждый засчитываемый approval содержит блок:

    <!-- PNO-REVIEW v1
    {
      "independent": true,
      "conflicts": [],
      "scope": "точные решения, файлы, функции или контракты, проверенные рецензентом",
      "evidence": ["ссылка на тест, воспроизводимый расчёт или контракт"],
      "verification": {
        "kind": "contract_review",
        "status": "passed",
        "method": "что именно независимо перепроверено"
      }
    }
    -->

Допустимые verification.kind: reproduction, formal_proof_review, contract_review, test_review. Допустимые статусы: passed, partial, not_applicable. Для passed обязателен method; для not_applicable — rationale. conflicts должен быть пустым массивом.

## 4. Пороги и точная версия

- Обычное изменение: один независимый reviewer.
- Высокорисковое изменение: два независимых reviewer; минимум один указывает passed verification.
- Автор PR, авторы коммитов и bot accounts не засчитываются.
- Approval обязан относиться к точному текущему head SHA.
- Любой новый commit аннулирует прежние approvals.
- Последний review данного reviewer является действующим; DISMISSED, COMMENTED или CHANGES_REQUESTED не сохраняет прежнее согласие.

Высокорисковые пути определены в independent-review-policy.v1.json. Изменение самой политики, verifier-а или schema всегда высокорисковое.

## 5. Особые критерии Ynifed

Рецензент отделяет запись решения от доказательства его истинности. Для Decision Archive проверяются авторство, альтернативы, контекст, revision и целостность журнала; SHA-256 hash chain не объявляется цифровой подписью. Для YNI проверяются grammar, типизированные рёбра, графовые ограничения, глубина обхода и детерминизм. Для Ynifed-Core фиксируются точные предпосылки, функция, контракты, ограничения SMT solver и границы доказательства. Синтаксический parse или конечный тест не доказывает общий контракт.

## 6. Автоматический gate

.github/workflows/independent-review-gate.yml публикует check PNO / independent-review для текущего head SHA. Он проверяет статус Review, автора PR, авторов коммитов, bot accounts, attestation и порог из independent-review-policy.v1.json. При отказе текущего PNO он отключает native auto-merge, если тот уже включён.

Первый bootstrap PR, добавляющий сам PNO verifier и workflow, не может быть проверен verifier-ом, отсутствующим в base branch. До слияния bootstrap PR требуется обычное независимое ручное ревью; последующие PR проходят PNO gate.

## 7. Ограничения

GitHub identity не доказывает квалификацию рецензента и не раскрывает скрытые конфликты. PNO проверяет структуру и текущую версию review, но не доказывает истинность инженерного решения. GitHub Ruleset должен отдельно сделать PNO / independent-review обязательным check; сам workflow не меняет настройки защиты ветки.