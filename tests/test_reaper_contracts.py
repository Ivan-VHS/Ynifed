from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ReaperContractSourceTests(unittest.TestCase):
    def test_all_reaper_sources_exist_and_are_nonempty(self) -> None:
        source_files = sorted([
            *ROOT.glob("src/**/*.rpr"),
            *ROOT.glob("tests/**/*.rpr"),
        ])
        self.assertTrue(source_files, "no Reaper source files found")
        for source_path in source_files:
            with self.subTest(path=source_path.relative_to(ROOT).as_posix()):
                self.assertGreater(source_path.stat().st_size, 0)
                self.assertEqual(source_path.suffix, ".rpr")

    def test_relative_imports_resolve_inside_repository(self) -> None:
        source_files = [
            *ROOT.glob("src/**/*.rpr"),
            *ROOT.glob("tests/**/*.rpr"),
        ]
        for source_path in source_files:
            source = source_path.read_text(encoding="utf-8")
            for imported in re.findall(r'^\s*import\s+"([^"]+)"\s+as\s+\w+', source, re.MULTILINE):
                resolved = (source_path.parent / imported).resolve()
                with self.subTest(source=source_path.name, imported=imported):
                    self.assertTrue(resolved.is_file(), f"unresolved Reaper import: {imported}")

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


    def test_decision_context_extension_contracts_are_exposed(self) -> None:
        expected = {
            "src/core/lifecycle.rpr": "lifecycle_transition_valid",
            "src/integrations/covenant.rpr": "covenant_link_valid",
            "src/analysis/temporal_diff.rpr": "temporal_similarity_valid",
            "src/maintenance/ghost_branches.rpr": "ghost_candidate_valid",
            "src/analytics/project_signals.rpr": (
                "project_signal_ratio_valid", "project_signal_week_valid",
            ),
            "src/security/audit.rpr": ("audit_entry_valid", "audit_signature_valid"),
            "src/integrations/ide_context.rpr": (
                "ide_context_valid", "ide_hover_request_valid",
            ),
            "src/analysis/architecture_risk.rpr": "architecture_risk_index_valid",
        }
        for relative_path, exported_names in expected.items():
            if isinstance(exported_names, str):
                exported_names = (exported_names,)
            path = ROOT / relative_path
            with self.subTest(contract=relative_path):
                self.assertTrue(path.is_file())
                source = path.read_text(encoding="utf-8")
                for exported_name in exported_names:
                    with self.subTest(export=exported_name):
                        self.assertIn(f"export craft {exported_name}", source)

    def test_extension_contract_fixture_references_all_new_domains(self) -> None:
        source = (ROOT / "tests/reaper_contracts.rpr").read_text(encoding="utf-8")
        for exported_name in (
            "lifecycle_transition_valid", "covenant_link_valid",
            "temporal_similarity_valid", "ghost_candidate_valid",
            "project_signal_ratio_valid", "project_signal_week_valid",
            "audit_entry_valid", "audit_signature_valid",
            "ide_context_valid", "ide_hover_request_valid", "architecture_risk_index_valid",
        ):
            with self.subTest(contract=exported_name):
                self.assertIn(exported_name, source)

    def test_reaper_contract_fixture_contains_core_assertions(self) -> None:
        source = (ROOT / "tests/reaper_contracts.rpr").read_text(encoding="utf-8")
        for expected in (
            "emotion_valid",
            "relation_time_valid",
            "snapshot_validate",
            "graph_relation_valid",
            "timeline_format_valid",
            "export_format_valid",
        ):
            with self.subTest(contract=expected):
                self.assertIn(expected, source)
        self.assertIn("assert(", source)


if __name__ == "__main__":
    unittest.main()
