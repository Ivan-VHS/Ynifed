# Repository Structure Profile — Ynifed

**Normative reference:** [Ivan-VHS Repository Structure Standard](https://github.com/Ivan-VHS/DAK/blob/main/docs/REPOSITORY_STRUCTURE_STANDARD.md).

This profile records the current canonical paths of Ynifed. It is an inventory of existing repository boundaries, not a claim that every planned capability has shipped.

## Canonical layout

| Concern | Existing canonical location | Responsibility |
|---|---|---|
| Project identity | README*.md, LICENSE, GETTING_STARTED*.md, FAQ*.md | Product scope, onboarding and user-facing project description |
| Architecture and status | ARCHITECTURE.md, PRODUCT_SYSTEM.md, CONTROL_CENTER.md | Architecture, product hierarchy and control-plane descriptions |
| Build configuration | CMakeLists.txt, pyproject.toml | Native build and existing project/tooling configuration |
| Application layer | apps/, desktop/ | User-facing applications and desktop integration |
| Native implementation | native/, src/, language/ | Native components, shared implementation and language/toolchain area |
| Data and contracts | database/, control-center/ | Data ownership and control-plane contracts; inspect schemas/manifests before path changes |
| Cross-project integration | integrations/, federation/ | Adapters and ecosystem boundaries |
| Verification | tests/, examples/ | Existing test suites, fixtures and runnable examples |
| Documentation and site | docs/, site/ | Technical/user documentation and publication source |
| Design and resources | design-system/, assets/ | Design tokens, UI resources and licensed visual material |
| Reproducible tooling | scripts/, tools/ | Validation, maintenance and build helpers |
| GitHub automation | .github/workflows/ | CI, release, language, branding and contract checks |

## Change rules

- Keep CMakeLists.txt and pyproject.toml at their current canonical locations until all tool consumers are mapped.
- Preserve the distinction between apps/, desktop/, native/, src/ and language/; do not collapse them by file extension.
- Treat database/, control-center/, integrations/ and federation/ as boundary-bearing domains.
- Tests and examples must remain linked to the features and contracts they verify.
- Localized root guides remain first-contact documents unless a synchronized localization migration is approved.

## Optional layers

A dedicated formal-proof, benchmark or generated-artifact directory is not required merely to complete this profile. Add such a layer only when there is a real toolchain, owner and repeatable validation process.
