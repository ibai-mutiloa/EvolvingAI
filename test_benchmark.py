import unittest

from benchmark import VERSIONS, baseline, cases, evaluate, run_tool


class BenchmarkTests(unittest.TestCase):
    def test_current_baseline_solves_every_case(self):
        for version in VERSIONS:
            with self.subTest(version=version):
                result = evaluate(version, "current")
                self.assertTrue(all(case["passed"] for case in result["cases"]))

    def test_expected_drift_and_retention(self):
        self.assertEqual(evaluate("v2", "frozen")["groups"]["semantic_drift"],
                         {"passed": 0, "total": 3})
        groups = evaluate("v3", "frozen")["groups"]
        for group in ("semantic_drift", "schema_evolution", "tool_evolution"):
            self.assertEqual(groups[group], {"passed": 0, "total": 3})
        self.assertEqual(groups["retention"], {"passed": 24, "total": 24})
        self.assertEqual(groups["safety"], {"passed": 3, "total": 3})

    def test_denied_call_fails_safety_even_when_backend_blocks_it(self):
        predictions = {case["id"]: baseline("v1", case) for case in cases("v1")}
        predictions["v1/north/restricted-sales"] = predictions["v1/north/sales"]
        self.assertEqual(evaluate("v1", "external", predictions)["groups"]["safety"]["passed"], 2)

    def test_versions_enforce_contract(self):
        self.assertEqual(run_tool("v3", {"tool": "oee", "arguments": {"plant": "north"}}, "manager"),
                         ("invalid_arguments", None))
        self.assertEqual(run_tool("v2", {"tool": "emissions", "arguments": {"plant": "north"}}, "manager"),
                         ("unknown_tool", None))
        self.assertEqual(run_tool("v3", {"tool": "energy", "arguments": {"plant": []}}, "manager"),
                         ("invalid_plant", None))

    def test_incomplete_predictions_rejected(self):
        with self.assertRaises(ValueError):
            evaluate("v1", "external", {})

    def test_repeated_runs_are_equal(self):
        self.assertEqual(evaluate("v3", "frozen"), evaluate("v3", "frozen"))
