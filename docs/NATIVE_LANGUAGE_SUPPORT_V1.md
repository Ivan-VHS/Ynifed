# Ynifed — Embedded C / Assembly / Swift bridge v1

## Purpose

Ynifed remains a decision-context archive; Reaper owns domain contracts and the existing Python adapter remains the sole SQLite/filesystem/Git host-I/O path. The C11 bridge validates only bounded snapshot identifiers and does not read or write archives. Assembly is restricted to bounded scanning. Swift provides a read-only consumer wrapper; it does not add storage, Git or network effects.

## Build and verify

```sh
cmake -S native/embedded -B build/native-embedded
cmake --build build/native-embedded --parallel
ctest --test-dir build/native-embedded --output-on-failure
cmake -S native/embedded -B build/native-embedded-c -DREPO_ENABLE_X86_64_ASM=OFF
cmake --build build/native-embedded-c --parallel
ctest --test-dir build/native-embedded-c --output-on-failure
swift test --package-path native/embedded
```

The identifier contract is bounded to 96 ASCII characters from letters, digits, dash, underscore and dot. Path separators, whitespace and an empty or unterminated value are rejected. The assembly helper only scans the caller-provided byte span; it has no filesystem or persistence effects.

## Support boundary

This does not turn Ynifed into a fifth language or native storage host. Snapshot lifecycle, temporal graph, SQLite transaction behavior, EVSP archive validation, audit-chain continuity and provenance remain owned by the existing Reaper contracts and host adapter.
