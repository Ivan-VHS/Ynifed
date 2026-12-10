import unittest

from ynifed_core.frameworks import (
    EvidenceLedger, FrameworkContract, FrameworkError, plan_frameworks,
)


class FrameworkScaleTests(unittest.TestCase):
    def test_three_layer_plan_tracks_dependencies_capabilities_and_effects(self):
        contracts = (
            FrameworkContract("source.inspect", "1.0.0", "source",
                              provides=("source.ast.v1",)),
            FrameworkContract("contract.check", "1.1.0", "verification",
                              dependencies=("source.inspect",),
                              requires=("source.ast.v1",),
                              provides=("contract.report.v1",)),
            FrameworkContract("proof.prepare", "1.0.0", "proof",
                              dependencies=("contract.check",),
                              requires=("contract.report.v1",)),
        )
        plan = plan_frameworks(contracts, ("proof.prepare",))
        self.assertEqual(
            plan.ordered_ids,
            ("source.inspect", "contract.check", "proof.prepare"),
        )
        self.assertFalse(plan.executable)
        self.assertIn("contract.report.v1", plan.granted_capabilities)

    def test_forbidden_host_effects_are_rejected(self):
        contracts = (
            FrameworkContract("unsafe.adapter", "1.0.0", "host",
                              effects=("filesystem.write",)),
        )
        with self.assertRaisesRegex(FrameworkError, "forbidden effect"):
            plan_frameworks(contracts, ("unsafe.adapter",))

    def test_evidence_requires_all_three_independent_channels(self):
        ledger = EvidenceLedger()
        ledger.add("implementation", "src/compiler.c")
        ledger.add("tests", "tests/compiler.test")
        self.assertFalse(ledger.review_ready)
        ledger.add("contracts", "contracts/compiler.v1.json")
        self.assertTrue(ledger.review_ready)

    def test_cycle_is_rejected(self):
        contracts = (
            FrameworkContract("alpha", "1.0.0", "test", dependencies=("beta",)),
            FrameworkContract("beta", "1.0.0", "test", dependencies=("alpha",)),
        )
        with self.assertRaisesRegex(FrameworkError, "cycle"):
            plan_frameworks(contracts, ("alpha",))


if __name__ == "__main__":
    unittest.main()
