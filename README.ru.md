# Ynifed

![Ynifed — Ivan-VHS portfolio hero](docs/uiux/hero.svg)

**IVAN-VHS / IMPERIAL NOIR & GLASS.** Проект входит в инженерный портфель с общей визуальной оболочкой; архив решений Ynifed, федеративные контракты и границы типизированных данных остаются определяющими. [Стандарт портфельного бренда](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_PORTFOLIO_BRAND_STANDARD_V1.md).

![Ivan-VHS](assets/ivan-vhs-brand.svg)

**Архив инженерных решений, язык графов репозиториев YNI и прототип компилятора для проверки контрактов.**

Ynifed объединяет три связанных, но независимо ограниченных инструмента: архив версионированных инженерных решений на Python, язык C11 для описания идентификаторов и связей репозиториев, а также alpha-прототип компилятора для проверки поддерживаемых контрактов функций.

[![CI](https://github.com/Ivan-VHS/Ynifed/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/Ynifed/actions/workflows/ci.yml)
[![Native C11 hardening](https://github.com/Ivan-VHS/Ynifed/actions/workflows/native-c11-hardening.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/Ynifed/actions/workflows/native-c11-hardening.yml)
[![Native function access](https://github.com/Ivan-VHS/Ynifed/actions/workflows/function-access-c.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/Ynifed/actions/workflows/function-access-c.yml)

## Настольное приложение

[**Скачать Ynifed Workbench — Windows x64**](https://github.com/Ivan-VHS/Ynifed/releases)

Настольное приложение сохраняет решения, показывает хронологический архив SQLite, открывает историю ревизий и сохраняет изменения с оптимистической проверкой версии. Данные остаются в локальном каталоге данных приложения; эта версия не синхронизируется с сервером. Теги версий (v*) прикрепляют Ynifed-Workbench-windows-x64.zip к GitHub Release.

Запуск из исходного кода: python desktop/ynifed_desktop.py.

## Компоненты

| Компонент | Назначение | Реализация |
|---|---|---|
| Decision Archive | Хранение решений, альтернатив, контекста, жизненного цикла и ссылок на источники | Пакет Python с SQLite и версионированным экспортом |
| YNI v1 | Описание идентификаторов и типизированных связей репозиториев; проверка и ограниченная трассировка графов | Лексер, парсер, валидатор и трассировщик на C11, только чтение |
| Ynifed-Core | Разбор поддерживаемого подмножества .ynf и проверка контрактов функций | Python frontend и движок доказательств; дополнительный адаптер Z3 |

Эти компоненты не имеют общей модели выполнения. Архив не является runtime компилятора. YNI не загружает содержимое репозиториев, не проходит аутентификацию на Git-хостинге, не загружает код соседних проектов и не изменяет удалённые репозитории.

## Установка

**Требования:** Python 3.10 или новее.

~~~sh
python -m pip install -e .
~~~

Установка дополнительной зависимости для SMT-доказательств:

~~~sh
python -m pip install -e ".[proof]"
~~~

Пакет предоставляет две консольные команды:

- ynifed — CLI архива решений.
- ynifedc — прототип доказательств Ynifed-Core.

## Работа с архивом решений

Сохраните решение, просмотрите хронологию проекта и проверьте локальную цепочку аудита:

~~~sh
ynifed capture "Use a bounded allocator" --project DAK --emotion uncertainty
ynifed timeline --project DAK
ynifed audit verify
~~~

Архив поддерживает структурированный экспорт, историю ревизий, сериализацию EVSP и добавляемую цепочку аудита SHA-256. Цепочка связывает целостность записей, но не является цифровой подписью.

## Проверка манифеста YNI

Соберите и запустите нативные тесты C11:

~~~sh
make -C native test
~~~

После сборки нативного бинарного файла проверьте и проследите включённый в репозиторий федеративный манифест:

~~~sh
native/build/ynifed-native validate language/examples/ivan-vhs-federation.yni
native/build/ynifed-native trace language/examples/ivan-vhs-federation.yni dak pytyliki 2
~~~

YNI прослеживает объявленные графовые связи с ограничением глубины пути. Он не анализирует исходный код репозиториев и не выполняет удалённые операции.

## Проверка модуля Ynifed-Core

~~~sh
ynifedc prove path/to/module.ynf --target-bits 64 --timeout-ms 5000 --json
~~~

Alpha-прототип принимает ограниченное подмножество исходного языка: объявления модулей, чистые скалярные функции, целочисленные и логические типы, requires, ensures, old, линейные тела доказательств, типизированные локальные привязки, assertions и returns. Неподдерживаемый синтаксис отклоняется, а не получает предполагаемую семантику.

| Результат | Значение |
|---|---|
| PROVEN | Решатель установил обязательство при сгенерированных предположениях |
| REFUTED | Решатель нашёл контрпример |
| UNKNOWN | Результат не установлен, в том числе из-за тайм-аута или недоступности решателя |

Только PROVEN проходит строгий шлюз. Отчёт связывает результат с хешем исходного файла и конфигурацией доказательства; он не является независимо проверяемым сертификатом.

## Нативная сборка

Корневой CMake-проект настраивает нативные библиотеки контрактов:

~~~sh
cmake -S . -B build
cmake --build build --parallel
ctest --test-dir build --output-on-failure
~~~

Основная точка запуска тестов YNI остаётся make -C native test.

## Архитектура и документация

- [Спецификация Ynifed-Core](docs/YNIFED_CORE_SPEC_V0_1.md)
- [Движок доказательств](docs/PROOF_ENGINE.md)
- [План загрузки компилятора](docs/BOOTSTRAP_ROADMAP.md)
- [Язык YNI v1](docs/yni_language_v1.md)
- [Архитектура нативной федерации](docs/native_federation_architecture.md)
- [Руководство по архиву решений](docs/user_guide.md)
- [Справочник API архива](docs/api_reference.md)
- [Архитектура и границы](docs/architecture.md)
- [Индекс документации](docs/README.md)

Ynifed распространяется по лицензии [MIT](LICENSE). При изменении соответствующих компонентов сохраняйте форматы архива, семантику жизненного цикла, проверку графов, грамматику YNI и поведение доказательств.

## Общая визуальная система

Репозиторий использует цветовую систему [IVHS Triad 22](design-system/IVHS_COLOR_SYSTEM_V1.md). Проверка канонического контракта 22 цветов:

~~~sh
python design-system/validate_palette.py
~~~

## Стандарт бренда Ivan-VHS

Репозиторий использует [стандарт бренда Ivan-VHS](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_BRAND_STANDARD_V1.md) для общего издательского оформления. Идентичность продукта, область применения и техническая зрелость остаются главными.

## Ресурсы для новичков

- [Начало работы](GETTING_STARTED.ru.md)
- [Частые вопросы](FAQ.ru.md)
