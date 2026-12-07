# Ynifed YNI Native Federation Preview — package manifest

- Package profile: `ynifed-native-preview-0.3.0`
- Language: YNI v1 (`.yni`)
- Native frontend: C11, no third-party runtime dependencies
- Federation fixture: six repositories, 30 directed non-self edges
- Explicit peer contracts: 15
- Read-only impact/reachability traces: 3
- Declared bundle ceiling: 524,288,000 bytes (500 MiB)
- Source-manifest ceiling: 8 MiB

## Build and verify

From the repository root:

```sh
make -C native clean test
```

## Package scope

This ZIP is a focused overlay for the existing `Ivan-VHS/Ynifed` repository. It contains the new YNI front end, the canonical federation fixture, native tests, updated repository guidance and documentation, and the CI check. It is not a full mirror of the existing decision-archive repository; apply it to the matching repository revision or use the associated feature branch.

## Explicit implementation limits

The 500 MiB value is a validated maximum envelope, not the size of this ZIP and not evidence of a generated 500 MiB archive. Binary bundle packing, streaming/chunked bundle import/export, 500 MiB round-trip tests, remote repository access, and peer-side runtime integration are not implemented in this preview.

`penetration` is strictly a local, read-only graph reachability/change-impact trace. It does not probe, authenticate to, load, execute, or modify a peer.
