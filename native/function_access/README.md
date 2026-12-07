# Native C Function Access core

Build: `cmake -S native/function_access -B build/function-access`, `cmake --build build/function-access --config Release`, `ctest --test-dir build/function-access --output-on-failure`.

Commands: `function_access list`, `function_access search <text>`, `function_access show <id>`, `function_access check`.

This C11 index describes the current Python/SQLite and reference-runtime backends without pretending they have already been ported. A C route is only marked native when an actual C implementation exists. Command catalogue entries do not execute application operations until C handlers are linked and tested.
