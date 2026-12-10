# VHS Polyglot ABI v1

Shared language-neutral boundary for modules written in C11, C++17/20 and C# (.NET 8+). Each module keeps its natural language; cross-language calls use a versioned C ABI.

This is an additive integration kit. Existing project languages, application logic, APIs, ownership and runtime choices remain unchanged. It does not make foreign-language modules executable by merely discovering a compiler.

## Contract
- Fixed-width numeric fields and versioned structures (`abi_version`, `struct_size`).
- C11 reference ABI; C++ stays behind `extern "C"`; C# uses blittable P/Invoke structures and Cdecl.
- UTF-8 borrowed strings; explicit pointer/buffer lengths and lifetimes for future APIs.
- Allocator owns deallocation. Never pass STL objects, C++ exceptions, managed references, delegates or GC handles through the boundary.
- Unknown modules and capabilities are denied. No automatic loading, plugin execution or privilege escalation.
- Every real module documents threading, cancellation, shutdown, errors, capabilities and resource bounds.

The shared ABI is process-local, not a network format. Use a versioned out-of-process protocol where native/managed runtime boundaries cannot be verified. NativeAOT exports require separate target-specific tests.

## Build
```sh
cmake -S polyglot -B build/polyglot -DCMAKE_BUILD_TYPE=Release
cmake --build build/polyglot --config Release --parallel
ctest --test-dir build/polyglot -C Release --output-on-failure
VHS_POLYGLOT_NATIVE_DIR="$PWD/build/polyglot/managed-native" dotnet run --project polyglot/csharp/VhsPolyglot.Smoke.csproj -c Release
```

CI runs the native and managed smoke tests on Windows, Linux and macOS. Passing smoke tests validates only ABI negotiation, not arbitrary module safety or adapter parity.
