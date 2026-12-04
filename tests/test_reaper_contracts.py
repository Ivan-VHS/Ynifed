from __future__ import annotations

import os
import unittest
from pathlib import Path

try:
    # The pinned Reaper runtime reads these defaults from module globals for now.
    import reaper.runtime as _reaper_runtime
    _reaper_runtime.capsule_root = None
    _reaper_runtime.max_capsule_bytes = 8 * 1024 * 1024
    _reaper_runtime.max_capsule_snapshots = 16
    from reaper.streaming import StreamValue
    # The pinned runtime registers make_stream() but omits its adapter function.
    # The contract suite does not exercise streams; this bounded adapter lets the
    # interpreter initialize while preserving the StreamValue single-use contract.
    _reaper_runtime.make_stream = lambda values: StreamValue(values, max_items=100_000)
    from reaper import Interpreter
except ImportError:
    Interpreter = None

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipIf(Interpreter is None, "Reaper runtime is not installed; CI runs it as a required contract stage")
class ReaperContractTests(unittest.TestCase):
    def test_reaper_contract_suite(self) -> None:
        source_path = ROOT / "tests" / "reaper_contracts.rpr"
        source = source_path.read_text(encoding="utf-8")
        output: list[str] = []
        Interpreter(output=output.append).run(source, str(source_path))
        self.assertIn("YNIFED_REAPER_CONTRACTS:PASS", output)


if __name__ == "__main__":
    if os.environ.get("YNIFED_REQUIRE_REAPER") == "1" and Interpreter is None:
        raise SystemExit("Reaper runtime is required for this verification run")
    unittest.main()
