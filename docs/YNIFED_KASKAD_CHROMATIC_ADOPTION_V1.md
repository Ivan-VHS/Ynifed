# Kaskad Chromatic Harmony adoption — Ynifed

**Status:** repository-specific integration profile v1.0.0  
**Canonical theory:** [Kaskad Chromatic Harmony v1](https://github.com/Ivan-VHS/Kaskad/blob/main/docs/KASKAD_CHROMATIC_HARMONY_THEORY_V1.md)  
**Machine profile:** [kaskad-chromatic-adapter.v1.json](../design-system/kaskad-chromatic-adapter.v1.json)

## Scope and palette ownership

native language/toolchain workbench, compiler diagnostics, package/docs surfaces and desktop integration. The existing Ynifed design-system tokens and native adapters remains the token authority. IVHS Triad 22 is the shared base contract; this adapter adds perceptual geometry, hue relations, contrast checks and constrained palette optimization without silently replacing local product tokens.

## Semantic role bindings

- **page:** design-system page token.
- **surface:** native workbench panels.
- **text:** source/technical text roles.
- **brand:** existing brand accent.
- **focus:** native keyboard focus.
- **status:** compiler/toolchain lifecycle roles.

## Non-recolorable domain information

- Preserve language syntax and diagnostic codes.
- Preserve build/conformance status and source-location meaning.
- Preserve runtime output and numeric evidence.
- Preserve native C11 interfaces and keyboard/DPI behavior.
- Keep status meaning paired with text, icon, shape or pattern.
- Treat hue as undefined when OKLab chroma C ≤ 0.0001; do not force neutral colors onto a hue circle.
- Verify actual foreground/background contrast: 4.5:1 normal text and 3:1 large text.
- KCH's weighted score is a context-specific decision aid, not an objective proof of beauty.

## Forge Shells adaptation

OBSIDIAN_MONOLITH for primary workbench focus; CRYO_ATLAS for compiler pipeline/package inspection. No animated signal for idle work.

Selected archetypes: OBSIDIAN_MONOLITH, CRYO_ATLAS. The uploaded source marks its Reaper/.ka syntax as reconstructed; it is a design sketch until checked against the reference runtime. Fault/busy/calm states must come from the real domain provider, never from load percentage alone.

Glass budget: Editor and terminal remain opaque; optional blur only on non-critical navigation.

## Acceptance checks

Palette schema validation, diagnostic contrast, native-language conformance and DPI/keyboard smoke tests.

The JSON profile is the machine-readable adapter contract. Canonical equations and model definitions remain owned by Kaskad; this repository owns its role mapping, local token source and domain-specific regression checks.
