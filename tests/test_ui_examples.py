import json
import unittest
from pathlib import Path


class UiExamples(unittest.TestCase):
    def test_downloadable_single_case_matches_the_order_scenario(self):
        from fixtureharbor.runner import run_case

        root = Path(__file__).resolve().parents[1]
        scenario = json.loads((root / "examples/orders.json").read_text(encoding="utf-8"))
        case = json.loads((root / "examples/case.json").read_text(encoding="utf-8"))
        result = run_case(scenario, case)
        self.assertTrue(result["passed"])
        self.assertEqual(len(result["steps"]), 2)
        self.assertEqual(result["steps"][-1]["actual"]["state"], "paid")
