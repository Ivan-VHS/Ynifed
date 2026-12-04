# Release build contract

Every stable tag builds:

- Python wheel and source distribution;
- one-file executable on the native Linux, Windows and macOS runner;
- smoke test of the executable's --version command;
- SHA-256 checksums for all published release assets.

The workflow tests the pinned Reaper contract suite before packaging. The Python application is the runnable product adapter; Reaper .rpr files are executed domain/CLI contracts. No native Reaper build of the SQLite application is claimed.

A branch named release/vX.Y.Z can be used to stage and build a release. Once both source and platform executable jobs pass, the publish job creates GitHub Release vX.Y.Z against that commit. The release tag is created by the publish job only after all build and smoke-test jobs pass.
