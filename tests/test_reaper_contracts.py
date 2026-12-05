from __future__ import annotations

import re
import unittest
from pathlib import Path

from ynifed.domain import (
    VALID_EMOTIONS,
    VALID_LIFECYCLE_STATUSES,
    VALID_RELATION_TYPES,
)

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
            for line in source.splitlines():
                line = line.strip()
                if not line.startswith('import "') or '" as ' not in line:
                    continue
                imported = line.split('"', 2)[1]
                resolved = (source_path.parent / imported).resolve()
                with self.subTest(source=source_path.name, imported=imported):
                    self.assertTrue(resolved.is_file(), f"unresolved Reaper import: {imported}")

    def test_reaper_domain_vocabularies_match_python_runtime(self) -> None:
        cases = (
            ("src/core/emotions.rpr", "VALID_EMOTIONS", VALID_EMOTIONS),
            ("src/core/relations.rpr", "VALID_RELATION_TYPES", VALID_RELATION_TYPES),
            ("src/core/lifecycle.rpr", "VALID_LIFECYCLE_STATUSES", VALID_LIFECYCLE_STATUSES),
        )
        for relative_path, constant_name, expected in cases:
            source = (ROOT / relative_path).read_text(encoding="utf-8")
            marker = f"export make {constant_name} := ["
            start = source.index(marker) + len(marker)
            end = source.index("]", start)
            actual = set(re.findall(r'"([^"]+)"', source[start:end]))
            with self.subTest(contract=relative_path):
                self.assertEqual(actual, set(expected))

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

    def test_central_pact_catalog_exports_boundary_contracts(self) -> None:
        path = ROOT / "src/core/pacts.rpr"
        self.assertTrue(path.is_file())
        source = path.read_text(encoding="utf-8")
        for exported_name in (
            "pact_snapshot_preconditions_valid",
            "pact_snapshot_shape_valid",
            "pact_snapshot_invariant_valid",
            "pact_branch_valid",
            "pact_relation_record_valid",
            "pact_metadata_entry_valid",
            "pact_emotion_valid",
            "pact_revision_transition_valid",
            "pact_lifecycle_transition_valid",
            "pact_relation_valid",
            "pact_resource_budget_valid",
            "pact_archive_bounds_valid",
            "pact_archive_header_valid",
            "pact_host_effect_valid",
            "pact_git_effect_valid",
            "pact_commit_gate_valid",
        ):
            with self.subTest(export=exported_name):
                self.assertIn(f"export craft {exported_name}", source)

    def test_reaper_contract_fixture_contains_pact_assertions(self) -> None:
        source = (ROOT / "tests/reaper_contracts.rpr").read_text(encoding="utf-8")
        for expected in (
            "pact_snapshot_preconditions_valid",
            "pact_branch_valid",
            "pact_relation_record_valid",
            "pact_revision_transition_valid",
            "pact_archive_bounds_valid",
            "pact_git_effect_valid",
        ):
            with self.subTest(contract=expected):
                self.assertIn(expected, source)
        self.assertIn("assert(", source)


if __name__ == "__main__":
    unittest.main()
