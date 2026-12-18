# План реорганизации дерева — Ynifed

**Базовый профиль:** [REPOSITORY_STRUCTURE_PROFILE.md](REPOSITORY_STRUCTURE_PROFILE.md).  
**Основной контур:** decision archive, YNI federation language, Ynifed Data Language и proof/compiler prototype.

## Сохраняемые канонические области

- `src/ynifed/` — decision archive and storage-facing application domain.
- `src/ynifed_core/` — proof/compiler prototype.
- `native/`, `language/` — C11 YNI front end, validators and bounded graph operations.
- `database/` — .ynq storage-language alpha.
- `apps/`, `desktop/`, `control-center/` — host surfaces.
- `tests/`, `docs/`, `tools/`, `site/`, `.github/workflows/` — evidence, documentation, automation and publication.

## Приоритетные действия

1. Явно закрепить владельца и входные точки каждой подсистемы: archive, Ynifed-Core, YNI, .ynq и desktop.
2. Удерживать .ynq отдельно от Reaper-owned NQL; не смешивать parser, storage contract и application query plans.
3. Сверить CMake, pyproject/package metadata, language grammars, schemas и CI discovery.
4. Добавить тесты на границы между native C11 API, Python archive и Reaper interfaces; каждый межрепозиторный contract должен иметь версию.
5. Проверить, что локальный YNI validation не описывается как live remote GitHub access или repository synchronization.
6. При переносе обновлять CLI entry points, imports, fixtures, docs index и workflow filters атомарно.

## Что не делать

Не сливать подсистемы только из-за общего бренда; не создавать конкурирующие копии языка/архива; не приписывать proof compiler production capabilities, которые не подтверждены тестами.

## Критерий завершения

Каждый domain запускается и проверяется по своей инструкции, contracts совпадают с реализацией, а чистый clone не зависит от локальных файлов пользователя.