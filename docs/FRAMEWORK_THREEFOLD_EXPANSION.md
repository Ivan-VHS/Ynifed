# Three-layer framework expansion

`ynifed_core.frameworks` adds contract validation, deterministic dependency planning, and a three-channel evidence ledger (implementation, tests, contracts). Plans are explicitly non-executable and deny host effects such as process spawning, network writes, filesystem writes, hardware writes, identity mutation and privilege escalation.

Run `PYTHONPATH=src python -m unittest tests.test_framework_scale -v` from the repository root.
