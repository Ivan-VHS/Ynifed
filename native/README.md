# Ynifed native YNI frontend

The native YNI parser, contract validator and directed-route tracer are a bounded C11/C17 subsystem. The public structs are caller-owned. Parsing a file is a host-I/O boundary that temporarily allocates at most 8 MiB + one NUL byte and releases it before returning; the parsed document remains caller-owned. On parse failure the output document is zeroed.

## Strict Make build

```sh
make -C native clean all test
make -C native clean test CFLAGS='-std=c17 -O2 -Wall -Wextra -Wpedantic -Werror'
make -C native sanitize
```

The sanitizer target uses AddressSanitizer and UndefinedBehaviorSanitizer. On supported GCC/Clang Linux builds, ASan also enables LeakSanitizer.

## CMake / CTest

```sh
cmake -S native -B build/ynifed-c11 -DYNIFED_C_STANDARD=11
cmake --build build/ynifed-c11 --parallel
ctest --test-dir build/ynifed-c11 --output-on-failure

cmake -S native -B build/ynifed-c17 -DYNIFED_C_STANDARD=17
cmake --build build/ynifed-c17 --parallel
ctest --test-dir build/ynifed-c17 --output-on-failure

cmake -S native -B build/ynifed-asan -DYNIFED_ENABLE_SANITIZERS=ON
cmake --build build/ynifed-asan --parallel
ctest --test-dir build/ynifed-asan --output-on-failure
```

GCC and Clang use `-Wall -Wextra -Wpedantic -Werror`; MSVC uses `/W4 /WX`. The native hardening workflow tests GCC, Clang with sanitizers and MSVC. Hardware and target-specific ABI claims remain outside this host-only frontend.


## Ynifed Data Language (.ynq)

The separate database-language profile lives in ynifed_db/. It provides bounded C11 parsing, typed field/unit checks, invariant validation and deterministic in-memory PROBE/EXPLAIN. Run it together with the YNI regression suite using make -C native test. It is not the Reaper NQL evaluator and does not provide durable Chronicle storage.
