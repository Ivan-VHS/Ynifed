# Ynifed Native Shell

Ynifed Native Shell is a Windows desktop control surface for the repository's existing tools. It is a native C11 Win32 application; it does not embed a browser, add a managed runtime, merge domain state, or replace the existing Python Decision Archive Workbench.

## Workspaces

- **Decision Archive** — launches the `ynifed` Python CLI against the local SQLite archive.
- **YNI Graph** — launches the C11 `ynifed-native` parser/validator and its bounded graph tracer.
- **Contract Proof** — launches `ynifedc` through `python -m ynifed_core`; a result other than `PROVEN` remains a non-passing proof outcome.
- **Function Access** — launches the C11 registry CLI. Its `check`, `list`, `search`, `show` and `run` commands retain the registry's existing capability boundary.
- **Profiles** — configure the selected executable and working directory. Relative paths resolve from the detected repository root.

The top command field edits the selected target's argument string. `F5` and `Ctrl+Enter` run it; `STOP` and `Esc` terminate the active local process (and its process tree when Windows job assignment is available); `CLEAR` and `Ctrl+L` clear the visible ring log. The console merges stdout and stderr, decodes UTF-8 with a local code-page fallback, and records the process exit code and elapsed time. Executable and working-directory profiles are stored in `%LOCALAPPDATA%\Ivan-VHS\Ynifed\shell.ini`; if local profile storage is unavailable, the UI reports that edits are session-only.

## Build

From the repository root on Windows with CMake and MSVC installed:

```powershell
python -m pip install -e ".[proof]"
cmake -S native -B build/native -A x64 -DYNIFED_C_STANDARD=11
cmake --build build/native --config Release --target ynifed-shell ynifed-native
cmake -S native/function_access -B build/function-access -A x64
cmake --build build/function-access --config Release --target function_access
```

The shell executable is `build/native/Release/ynifed-shell.exe`. The default YNI and Function Access profiles point to the corresponding `Release` builds. The Python profiles use `python` from `PATH`; change the executable in **Profiles** to select a virtual-environment interpreter.

For a non-MSVC build, use the generator and compiler appropriate to the Windows environment. The native project supports C11 and C17 through `YNIFED_C_STANDARD`; the shell inherits that standard and is built only on Windows.

## Default commands

The profiles use commands verified against the current repository entry points:

```text
python -m ynifed timeline --format list
python -m ynifed_core prove examples/safe_increment.ynf --target-bits 64 --timeout-ms 5000 --json
build/native/Release/ynifed-native.exe validate language/examples/ivan-vhs-federation.yni
build/function-access/Release/function_access.exe check
```

The Python targets require the package to be installed in the selected interpreter (`python -m pip install -e .` or `python -m pip install -e ".[proof]"`). A missing executable or working directory is reported in the console; it is not shown as a successful/ready subsystem.

## Boundaries

- The shell launches local commands only. It does not perform GitHub operations or remote repository writes.
- The Decision Archive retains ownership of its SQLite transactions, revisions, audit chain and export formats.
- YNI remains a bounded manifest language and read-only graph tracer; it does not crawl repository source or fetch remotes.
- Ynifed-Core retains its parser, supported syntax subset and proof semantics. `UNKNOWN` and `REFUTED` are not upgraded by the UI.
- Function Access only executes actions exposed by the existing native registry.
- The shell's run counters, exit code, PID and elapsed time come from this process bridge; it does not invent tool health telemetry.