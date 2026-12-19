# Contributing to Ynifed

Thank you for helping improve Ynifed. Keep changes small, reviewable and consistent with the repository's documented boundaries.

## Before changing files

1. Read [README](README.md), [the documentation index](docs/README.md) and [the repository structure profile](docs/REPOSITORY_STRUCTURE_PROFILE.md).
2. Locate the canonical implementation and contract before adding a new module or a second copy.
3. Identify affected build files, schemas, tests, release workflows and cross-repository consumers.
4. Keep generated files, build output, local configuration and secrets out of commits.

## Branches and pull requests

Use a short-lived branch such as feature/..., fix/..., docs/..., refactor/... or chore/.... Open a pull request against main. Explain the problem, the scope, the paths changed, compatibility impact and verification performed. Separate structural moves from behavior changes.

## Moving files

Use git mv. Move one domain at a time, then update imports, build manifests, tests, fixtures, documentation links, GitHub Actions path filters, packaging and CODEOWNERS. Review with:

~~~sh
git diff --cached --find-renames --summary
git log --follow -- path/to/moved-file
~~~

Do not rewrite history or force-push main for cosmetic cleanup.

## Verification

Run the relevant tests and build commands from README. For structural changes also run:

~~~sh
bash tools/verify_repository_structure.sh
~~~

A clean clone should build or validate using only tracked files and documented dependencies. Do not claim a feature is implemented unless source and tests support that status.

## Commit messages

Use Conventional Commit prefixes where practical: feat, fix, docs, refactor, test, build, ci and chore.
