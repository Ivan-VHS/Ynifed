"""Source-level validation for the canonical Reaper .rpr domain contracts.

The pinned Reaper interpreter currently fails during builtin registration because
several helpers are undefined. Do not claim runtime execution: validate import
integrity, exported predicates and the source contract's references instead.
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACT_PATH = ROOT / "tests" / "reaper_contracts.rpr"

EXPECTED_EXPORTS = {
    "src/core/emotions.rpr": {"emotion_valid", "emotion_all"},
    "src/core/relations.rpr": {"relation_valid", "relation_time_valid"},
    "src/core/snapshot.rpr": {"snapshot_content_valid", "snapshot_validate", "snapshot_emotion_valid"},
    "src/core/graph.rpr": {"graph_relation_valid"},
    "src/cli/capture.rpr": {"capture_valid"},
    "src/cli/branch.rpr": {"branch_valid"},
    "src/cli/relate.rpr": {"relate_valid"},
    "src/cli/timeline.rpr": {"timeline_format_valid"},
    "src/cli/evolve.rpr": {"evolve_valid"},
    "src/cli/export.rpr": {"export_format_valid"},
}


class ReaperContractSourceTests(unittest.TestCase):
    def test_every_reaper_import_resolves(self):
        files = sorted([*ROOT.glob("src/**/*.rpr"), *ROOT.glob("tests/**/*.rpr")])
        self.assertTrue(files, "no Reaper source files were found")
        for source_path in files:
            source = source_path.read_text(encoding="utf-8")
            for imported in re.findall(r'^\s*import\s+"([^"]+)"', source, flags=re.MULTILINE):
                resolved = (source_path.parent / imported).resolve()
                self.assertTrue(resolved.is_file(), f"{source_path.relative_to(ROOT)} imports missing {imported}")

    def test_required_domain_predicates_are_exported(self):
        for relative_path, expected in EXPECTED_EXPORTS.items():
            path = ROOT / relative_path
            source = path.read_text(encoding="utf-8")
            exported = set(re.findall(r"^\s*export\s+craft\s+([A-Za-z_]\w*)\s*\(", source, flags=re.MULTILINE))
            self.assertTrue(expected.issubset(exported), f"{relative_path}: missing {sorted(expected - exported)}")

    def test_test_contract_references_real_exports(self):
        source = CONTRACT_PATH.read_text(encoding="utf-8")
        aliases = {
            alias: (CONTRACT_PATH.parent / imported).resolve()
            for imported, alias in re.findall(
                r'^\s*import\s+"([^"]+)"\s+as\s+([A-Za-z_]\w*)',
                source,
                flags=re.MULTILINE,
            )
        }
        self.assertTrue(aliases, "contract suite has no module imports")
        references = re.findall(r'\b([A-Za-z_]\w*)\["([A-Za-z_]\w*)"\]\s*\(', source)
        self.assertTrue(references, "contract suite has no exported predicate calls")
        for alias, function in references:
            self.assertIn(alias, aliases, f"unknown module alias: {alias}")
            module_source = aliases[alias].read_text(encoding="utf-8")
            exported = set(re.findall(
                r"^\s*export\s+craft\s+([A-Za-z_]\w*)\s*\(",
                module_source,
                flags=re.MULTILINE,
            ))
            self.assertIn(function, exported, f"{alias} does not export {function}")

    def test_emotion_and_relation_registries_are_complete(self):
        emotions = (ROOT / "src/core/emotions.rpr").read_text(encoding="utf-8")
        relations = (ROOT / "src/core/relations.rpr").read_text(encoding="utf-8")
        for name in (
            "focus", "frustration", "breakthrough", "uncertainty",
            "confidence", "confusion", "satisfaction",
        ):
            self.assertIn(f'"{name}"', emotions)
        for name in (
            "extends", "depends_on", "contradicts",
            "inspired_by", "replaces", "parallel",
        ):
            self.assertIn(f'"{name}"', relations)

    def test_contract_suite_has_assertions_and_success_marker(self):
        source = CONTRACT_PATH.read_text(encoding="utf-8")
        self.assertGreaterEqual(source.count("assert("), 15)
        self.assertIn('emit "YNIFED_REAPER_CONTRACTS:PASS"', source)


if __name__ == "__main__":
    unittest.main()
