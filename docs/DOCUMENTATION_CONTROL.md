# Documentation control

**Scope:** Ynifed language, compiler, native interfaces, federation and user guidance.

Use the [documentation compression and integrity standard](DOCUMENTATION_COMPRESSION_STANDARD.md) for all documentation changes.

## Required preservation

| Area | Details that must remain exact |
|---|---|
| Language | Grammar, tokenization, operator/keyword spelling, precedence and accepted syntax |
| Types and values | Type rules, coercions, literals, bounds, null/empty behavior and diagnostics |
| Compiler | Stage ownership, IR shape, validation order and backend maturity |
| Native boundary | ABI, calling convention, layout, alignment, ownership and error propagation |
| Runtime | Effects, resource limits, determinism, persistence and host capabilities |
| Tooling | Build prerequisites, commands, flags, configuration paths and expected output |
| Evidence | Executable implementation versus specification, examples, tests and roadmap |

## Publication checklist

- [ ] Verify grammar and examples against parser/compiler tests.
- [ ] Preserve stable diagnostic names/codes and source-span behavior.
- [ ] Check native contracts and schema versions against headers and tests.
- [ ] Mark proposed or partial language/backend work honestly.
- [ ] Keep README and topic index links current; verify all relative paths.
- [ ] Keep translated technical meaning and safety limits aligned.
