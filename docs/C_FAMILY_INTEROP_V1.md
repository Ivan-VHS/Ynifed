# C-family interoperability profile v1

**Repository:** `Ivan-VHS/Ynifed`  
**Status:** bounded build-and-test fixtures; existing storage and host-I/O ownership is unchanged.

## Supported surfaces

| Language | Pinned surface | Verification |
|---|---|---|
| C | C11 | CMake, boundary, assembly and Swift checks |
| C++ | C++20 | Strict-warning CMake target and `std::optional` wrapper over the C ABI |
| C# | C# 12 / .NET 8 | P/Invoke against a dedicated shared C library |
| Objective-C | Clang + Foundation | macOS compile-and-run probe |
| Objective-C++ | Clang++ / C++20 + Foundation | macOS compile-and-run probe |
| Assembly | GNU AS, NASM and Cortex-M4 Thumb | Existing host and cross-assembly checks |
| Swift | Swift 6 | Existing SwiftPM/XCTest checks |

## ABI boundary

All bridges use only the C ABI from `embedded-c/include/ivhs_native.h`: fixed-width `int32_t`, caller-owned output pointer, explicit null and signed-overflow rejection. No pointer is retained and no allocation is performed. C++ maps native status to `std::optional<int32_t>`; exceptions do not cross the ABI. C# uses Cdecl and `UnmanagedType.I1` for native `bool`. Objective-C and Objective-C++ call the same C function inside `@autoreleasepool`. The shared `ivhs_native_interop` library exists only for the .NET probe; existing static and Swift consumers are unchanged.

## Build and test

```sh
cmake -S examples/native-languages -B build/native-languages -DCMAKE_BUILD_TYPE=Release -DIVHS_C_STANDARD=11
cmake --build build/native-languages --parallel
ctest --test-dir build/native-languages --output-on-failure
cmake --build build/native-languages --target ivhs_native_shared
LD_LIBRARY_PATH="$PWD/build/native-languages" dotnet run --project examples/native-languages/csharp/NativeInterop.csproj --configuration Release
swift test --package-path examples/native-languages
```

Objective-C and Objective-C++ probes run on macOS CI. This does not move archive lifecycle, SQLite, filesystem, Git or network effects into foreign-language bridges.

## Not claimed

CUDA, HIP, OpenCL C, C23, GPU execution, Windows x64 assembly and arbitrary compiler/ABI combinations are not enabled without dedicated pinned toolchains and evidence.
