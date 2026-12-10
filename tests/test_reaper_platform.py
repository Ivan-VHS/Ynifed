from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from ynifed_core.reaper_platform import (
    ReaperManifestError, resolve_workspace_read, validate_reaper_manifest,
)


class ReaperPlatformManifestTests(unittest.TestCase):
    def test_accepts_explicit_read_only_effects(self) -> None:
        result = validate_reaper_manifest(
            {"contract": "reaper.platform-runtime/v1", "module": "project.scan",
             "effects": ["filesystem.read", "system.info"]},
            "src/project_scan.rpr",
        )
        self.assertIn("filesystem.read", result.operations)
        self.assertIn("device.enumerate", result.operations)

    def test_denies_ungranted_driver_effect(self) -> None:
        with self.assertRaises(ReaperManifestError):
            validate_reaper_manifest(
                {"contract": "reaper.platform-runtime/v1", "module": "driver.setup",
                 "effects": ["driver.admin"]},
                "driver_setup.rpr",
            )

    def test_workspace_path_is_confined(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            workspace = Path(directory).resolve()
            expected = (workspace / "src" / "job.rpr").resolve()
            self.assertEqual(
                resolve_workspace_read(workspace, Path("src") / "job.rpr"),
                expected,
            )
            with self.assertRaises(ReaperManifestError):
                resolve_workspace_read(workspace, Path("..") / "outside.rpr")
            with self.assertRaises(ReaperManifestError):
                resolve_workspace_read(workspace, "notes.txt")


if __name__ == "__main__":
    unittest.main()
