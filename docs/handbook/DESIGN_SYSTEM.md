# Дизайн-система — Ynifed

## Ivan-VHS palette
Чёрный Asphalt `#101112`, белый Paper `#F4F1E8`, Signal Yellow `#F2D400`, Graphite `#777B80`, Line `#2A2D30`. Компоненты визуально различаются меткой и подписью; не полагайся только на оттенок.

## Component UI
- Каждая поверхность показывает собственное имя, version, execution context и status.
- Схема интеграций использует стрелки с направлением зависимости и ownership labels.
- Prototype, alpha, supported и verified — разные слова/состояния.
- История решений отображается с revision и timestamp; не обещай cloud sync для local-only архива.
- Технические identifiers и schema versions — monospace.

![Ynifed handbook cover](assets/cover.svg)

Содержательные схемы доступны в SVG и текстовом виде. UI не должен визуально сливать отдельные компоненты в одну неразличимую платформу.