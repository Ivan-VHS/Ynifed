from __future__ import annotations

import os
import unittest
from pathlib import Path

try:
    import reaper.runtime as reaper_runtime
    from reaper import Interpreter

    # The pinned upstream runtime currently references capsule_root as an
    # optional module global without declaring a constructor default. Ynifed's
    # contract suite does not exercise capsule persistence, so keep it disabled.
    if not hasattr(reaper_runtime, "capsule_root"):
        reaper_runtime.capsule_root = None
except ImportError:
    Interpreter = None
    reaper_runtime = None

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
