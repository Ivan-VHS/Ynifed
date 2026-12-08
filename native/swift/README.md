# Ynifed C11 + Swift source preflight

A small C11 byte-level guard with a Swift 6 facade for local `.yni` source files. It rejects files over a caller-supplied byte limit, NUL and unsupported control bytes, and returns byte/line counts before the full YNI parser runs.

This is intentionally not a second YNI parser: grammar, repository contracts, typed edges and read-only route validation remain owned by `native/src/ynifed.c`. The preflight never contacts GitHub, loads peer code or mutates repositories.

Run `swift test --package-path native/swift` from the repository root.