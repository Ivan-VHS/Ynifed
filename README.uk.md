# Ynifed

![Ynifed — Ivan-VHS portfolio hero](docs/uiux/hero.svg)

**IVAN-VHS / IMPERIAL NOIR & GLASS.** Проєкт є частиною інженерного портфеля зі спільною візуальною оболонкою; архів рішень Ynifed, федеративні контракти та межі типізованих даних залишаються визначальними. [Стандарт бренду портфеля](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_PORTFOLIO_BRAND_STANDARD_V1.md).

![Ivan-VHS](assets/ivan-vhs-brand.svg)

**Архів інженерних рішень, мова графів репозиторіїв YNI та прототип компілятора для перевірки контрактів.**

Ynifed об’єднує три пов’язані, але незалежно обмежені інструменти: архів версіонованих інженерних рішень на Python, мову C11 для опису ідентифікаторів і зв’язків репозиторіїв, а також alpha-прототип компілятора для перевірки підтримуваних контрактів функцій.

[![CI](https://github.com/Ivan-VHS/Ynifed/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/Ynifed/actions/workflows/ci.yml)
[![Native C11 hardening](https://github.com/Ivan-VHS/Ynifed/actions/workflows/native-c11-hardening.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/Ynifed/actions/workflows/native-c11-hardening.yml)
[![Native function access](https://github.com/Ivan-VHS/Ynifed/actions/workflows/function-access-c.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/Ynifed/actions/workflows/function-access-c.yml)

## Настільний застосунок

[**Завантажити Ynifed Workbench — Windows x64**](https://github.com/Ivan-VHS/Ynifed/releases)

Настільний застосунок зберігає рішення, показує хронологічний архів SQLite, відкриває історію ревізій і зберігає зміни з оптимістичною перевіркою версії. Дані залишаються в локальному каталозі даних застосунку; ця версія не синхронізується із сервером. Теги версій (v*) додають Ynifed-Workbench-windows-x64.zip до GitHub Release.

Запуск із вихідного коду: python desktop/ynifed_desktop.py.

## Компоненти

| Компонент | Призначення | Реалізація |
|---|---|---|
| Decision Archive | Зберігання рішень, альтернатив, контексту, життєвого циклу та посилань на джерела | Пакет Python із SQLite і версіонованим експортом |
| YNI v1 | Опис ідентифікаторів і типізованих зв’язків репозиторіїв; перевірка та обмежена трасировка графів | Лексер, парсер, валідатор і трасувальник на C11, лише читання |
| Ynifed-Core | Розбір підтримуваної підмножини .ynf і перевірка контрактів функцій | Python frontend і рушій доведень; додатковий адаптер Z3 |

Ці компоненти не мають спільної моделі виконання. Архів не є runtime компілятора. YNI не завантажує вміст репозиторіїв, не проходить автентифікацію на Git-хостингу, не завантажує код сусідніх проєктів і не змінює віддалені репозиторії.

## Встановлення

**Вимоги:** Python 3.10 або новіший.

~~~sh
python -m pip install -e .
~~~

Встановлення додаткової залежності для SMT-доведень:

~~~sh
python -m pip install -e ".[proof]"
~~~

Пакет надає дві консольні команди:

- ynifed — CLI архіву рішень.
- ynifedc — прототип доведень Ynifed-Core.

## Робота з архівом рішень

Збережіть рішення, перегляньте хронологію проєкту та перевірте локальний ланцюжок аудиту:

~~~sh
ynifed capture "Use a bounded allocator" --project DAK --emotion uncertainty
ynifed timeline --project DAK
ynifed audit verify
~~~

Архів підтримує структурований експорт, історію ревізій, серіалізацію EVSP і ланцюжок аудиту SHA-256, до якого додаються нові записи. Ланцюжок пов’язує цілісність записів, але не є цифровим підписом.

## Перевірка маніфесту YNI

Зберіть і запустіть нативні тести C11:

~~~sh
make -C native test
~~~

Після збирання нативного бінарного файла перевірте та простежте федеративний маніфест із репозиторію:

~~~sh
native/build/ynifed-native validate language/examples/ivan-vhs-federation.yni
native/build/ynifed-native trace language/examples/ivan-vhs-federation.yni dak pytyliki 2
~~~

YNI простежує оголошені графові зв’язки з обмеженням глибини шляху. Він не аналізує вихідний код репозиторіїв і не виконує віддалені операції.

## Перевірка модуля Ynifed-Core

~~~sh
ynifedc prove path/to/module.ynf --target-bits 64 --timeout-ms 5000 --json
~~~

Alpha-прототип приймає обмежену підмножину вихідної мови: оголошення модулів, чисті скалярні функції, цілочисельні та логічні типи, requires, ensures, old, лінійні тіла доведень, типізовані локальні прив’язки, assertions і returns. Непідтримуваний синтаксис відхиляється, а не отримує припущену семантику.

| Результат | Значення |
|---|---|
| PROVEN | Розв’язувач встановив зобов’язання за згенерованих припущень |
| REFUTED | Розв’язувач знайшов контрприклад |
| UNKNOWN | Результат не встановлено, зокрема через тайм-аут або відсутність розв’язувача |

Лише PROVEN проходить суворий шлюз. Звіт пов’язує результат із хешем вихідного файла та конфігурацією доведення; він не є незалежно перевірюваним сертифікатом.

## Нативне збирання

Кореневий CMake-проєкт налаштовує нативні бібліотеки контрактів:

~~~sh
cmake -S . -B build
cmake --build build --parallel
ctest --test-dir build --output-on-failure
~~~

Основною точкою запуску тестів YNI залишається make -C native test.

## Архітектура та документація

- [Специфікація Ynifed-Core](docs/YNIFED_CORE_SPEC_V0_1.md)
- [Рушій доведень](docs/PROOF_ENGINE.md)
- [План завантаження компілятора](docs/BOOTSTRAP_ROADMAP.md)
- [Мова YNI v1](docs/yni_language_v1.md)
- [Архітектура нативної федерації](docs/native_federation_architecture.md)
- [Посібник з архіву рішень](docs/user_guide.md)
- [Довідник API архіву](docs/api_reference.md)
- [Архітектура та межі](docs/architecture.md)
- [Індекс документації](docs/README.md)

Ynifed поширюється за ліцензією [MIT](LICENSE). Під час зміни відповідних компонентів зберігайте формати архіву, семантику життєвого циклу, перевірку графів, граматику YNI та поведінку доведень.

## Спільна візуальна система

Репозиторій використовує кольорову систему [IVHS Triad 22](design-system/IVHS_COLOR_SYSTEM_V1.md). Перевірка канонічного контракту 22 кольорів:

~~~sh
python design-system/validate_palette.py
~~~

## Стандарт бренду Ivan-VHS

Репозиторій використовує [стандарт бренду Ivan-VHS](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_BRAND_STANDARD_V1.md) для спільного видавничого оформлення. Ідентичність продукту, сфера застосування та технічна зрілість залишаються головними.

## Ресурси для початківців

- [Початок роботи](GETTING_STARTED.uk.md)
- [Поширені запитання](FAQ.uk.md)
