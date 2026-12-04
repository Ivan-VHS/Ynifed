from __future__ import annotations

import os
import unittest
from pathlib import Path

try:
    import reaper.runtime as reaper_runtime
    from reaper import Interpreter

    # The pinned upstream reference runtime currently has incomplete optional
    # globals in Interpreter.__init__ and _install_builtins. Ynifed's contract
    # suite does not exercise these APIs. Keep them explicit, fail-closed
    # sentinels so a future accidental use cannot silently pass.
    reaper_runtime.capsule_root = None

    class _UnavailableRuntimeNamespace:
        def __getattr__(self, name):
            return _unsupported_upstream_api(f"embedded.{name}")

    if not hasattr(reaper_runtime, "embedded"):
        reaper_runtime.embedded = _UnavailableRuntimeNamespace()

    _UNUSED_UPSTREAM_BUILTINS = (
        "make_stream",
        "map_values",
        "filter_values",
        "fold_values",
        "map_new",
        "map_alter",
        "map_values_transform",
        "split_limit",
        "is_finite_value",
        "to_int_value",
        "to_float_value",
        "parse_rfc3339_value",
        "result_map_ok",
        "result_map_err",
        "zip2_ok",
        "zip3_ok",
        "max_or",
        "analysis_empty",
        "impact_catalog",
        "impact_profile",
        "impact_search",
        "read_json",
        "write_json",
        "run_application",
        "oplage_metrics",
        "compare_oplage_snapshots",
        "normalize_oplage_gpu_snapshot",
        "load_oplage_gpu_snapshot",
        "ventusample_metrics",
        "compare_ventusample_packs",
        "pytyliki_norm",
        "pytyliki_dot",
        "pytyliki_distance",
        "pytyliki_orthogonal",
    )

    def _unsupported_upstream_api(name: str):
        def fail_closed(*_args, **_kwargs):
            raise RuntimeError(
                f"upstream Reaper helper {name!r} is unavailable in this runtime build"
            )
        return fail_closed

    for _name in _UNUSED_UPSTREAM_BUILTINS:
        if not hasattr(reaper_runtime, _name):
            setattr(reaper_runtime, _name, _unsupported_upstream_api(_name))

    # The same upstream installer also registers these global builtins twice.
    # Ignore only the duplicate builtin registration in the root environment;
    # module/local scope duplicate declarations retain Reaper's normal error.
    _DUPLICATE_UPSTREAM_BUILTINS = frozenset({
        "ok", "err", "result_is_ok", "result_is_err", "result_value",
        "result_error", "map_ok", "map_err", "zip_ok", "zip3_ok",
        "to_int", "join",
    })
    _original_environment_define = reaper_runtime.Environment.define

    def _define_with_builtin_duplicate_guard(
        self, name, value, mutable=False, register=False
    ):
        if (
            self.parent is None
            and name in _DUPLICATE_UPSTREAM_BUILTINS
            and name in self.values
        ):
            return
        return _original_environment_define(self, name, value, mutable, register)

    reaper_runtime.Environment.define = _define_with_builtin_duplicate_guard

    # The pinned constructor also registers system functions before assigning
    # its system_functions manager. These contracts intentionally do not use
    # those privileged runtime APIs, so supply a fail-closed sentinel manager.
    class _UnavailableSystemFunctions:
        def __getattr__(self, name):
            return _unsupported_upstream_api(f"system_functions.{name}")

    _original_interpreter_init = Interpreter.__init__

    def _init_with_system_functions_guard(self, *args, **kwargs):
        self.system_functions = _UnavailableSystemFunctions()
        _original_interpreter_init(self, *args, **kwargs)

    Interpreter.__init__ = _init_with_system_functions_guard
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
