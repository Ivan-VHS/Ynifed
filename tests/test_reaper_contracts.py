from __future__ import annotations

import unittest
from pathlib import Path

try:
    import reaper.parser as reaper_parser

    # The pinned parser references this intended recursion guard without a
    # module-level declaration. Keep the test value explicit and bounded.
    if not hasattr(reaper_parser, "MAX_EXPRESSION_DEPTH"):
        reaper_parser.MAX_EXPRESSION_DEPTH = 256
    parse = reaper_parser.parse
except ImportError:
    parse = None

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipIf(parse is None, "Pinned Reaper parser is required in CI")
class ReaperContractSourceTests(unittest.TestCase):
    def test_all_reaper_sources_parse(self) -> None:
        source_files = sorted([
            *ROOT.glob("src/**/*.rpr"),
            *ROOT.glob("tests/**/*.rpr"),
        ])
        self.assertTrue(source_files, "no Reaper source files found")
        for source_path in source_files:
            with self.subTest(path=source_path.relative_to(ROOT).as_posix()):
                parse(source_path.read_text(encoding="utf-8"), str(source_path))

    def test_emotional_vocabulary_matches_domain_contract(self) -> None:
        source = (ROOT / "src/core/emotions.rpr").read_text(encoding="utf-8")
        expected = {
            "focus", "frustration", "breakthrough", "uncertainty",
            "confidence", "confusion", "satisfaction",
        }
        for emotion in expected:
            with self.subTest(emotion=emotion):
                self.assertIn(f'"{emotion}"', source)

    def test_relation_vocabulary_matches_domain_contract(self) -> None:
        source = (ROOT / "src/core/relations.rpr").read_text(encoding="utf-8")
        expected = {
            "extends", "depends_on", "contradicts",
            "inspired_by", "replaces", "parallel",
        }
        for relation in expected:
            with self.subTest(relation=relation):
                self.assertIn(f'"{relation}"', source)

    def test_cli_contracts_are_separated_by_command(self) -> None:
        expected = {
            "capture.rpr": "capture_valid",
            "branch.rpr": "branch_valid",
            "relate.rpr": "relate_valid",
            "timeline.rpr": "timeline_format_valid",
            "evolve.rpr": "evolve_valid",
            "export.rpr": "export_format_valid",
        }
        for filename, exported_name in expected.items():
            path = ROOT / "src/cli" / filename
            with self.subTest(command=filename):
                self.assertTrue(path.is_file())
                self.assertIn(f"export craft {exported_name}", path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
