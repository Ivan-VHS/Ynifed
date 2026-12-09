# Native Shell UX 2027 — NEXT-10

## Outcome
Improve the existing local-first Tk decision archive workbench and the separate Windows-only C11 Function Access utility with clearer focus, larger targets, explicit no-data feedback and keyboard navigation. Preserve SQLite revision/audit semantics and registry capability gates.

## Known / Inferred / Unknown
- **Known:** The C11 Function Access GUI is built only on Windows and calls the existing registry. The supported decision archive desktop app uses the existing Tk host and local SQLite storage.
- **Inferred:** Stable labels and shortcuts make the native utility easier to operate; correcting the shared UX map avoids future work being routed as if no desktop UI exists.
- **Unknown:** Windows compiler/runtime behavior and assistive-technology exposure require Windows CI and desktop testing.

## Ten stages

| # | Stage / outcome | Dependency and reason | Acceptance evidence | Risk / contingency | Confidence | Status |
|---:|---|---|---|---|---|---|
| 1 | Inspect local-first Tk archive and Win32 utility targets | Avoid inventing a new shell | README, Tk app, CMake and Function Access source inspected | Keep archive UI separate from the native utility | High | Complete |
| 2 | Preserve registry execution gates | Function Access is read-only inventory plus connected handlers | Run still checks fa_registry_action_available | No new remote/Git/device capabilities | High | Complete |
| 3 | Add named Function Access zones | Clarify search, matches and boundary detail | Static labels and separate control regions | Keep existing registry vocabulary | High | Implemented |
| 4 | Improve native target sizes and min window geometry | Avoid clipped or hard-to-hit controls | 44–48px targets and 960x640 minimum window | Verify at Windows DPI scaling | Medium | Implemented |
| 5 | Add Ctrl+F/Escape/F5/Ctrl+Enter | Keyboard-first command path | Accelerator table maps to existing handlers | Avoid duplicate invocation with keyboard fallback | Medium | Implemented |
| 6 | Harden accelerator and message-loop lifecycle | Native input resources need deterministic cleanup | HACCEL destroyed; GetMessage failure handled | Windows-only runtime still needed | High | Implemented |
| 7 | Correct the shared UX product map | Remove stale “no GUI” statement | Row now describes existing Tk archive and Win32 utility | Do not confuse Tk host with native Win32 component | High | Implemented |
| 8 | Run Python/Tk and Windows C11 tests | Verify archive UX and native utility behavior | Tk smoke plus Windows CI result | No local desktop or Windows build runner in this session | High | Ready for CI |
| 9 | Review keyboard access and local-data boundary | Ensure shortcuts stay inside the main workbench and no screen implies remote sync | Tk focus/shortcut smoke, Windows keyboard test and local SQLite regression | Preserve audit and optimistic version semantics | Medium | Pending |
| 10 | Resolve CI/review findings | Delivery gate | Green CI and resolved review | No runtime or YNI semantic expansion | Medium | Pending |
