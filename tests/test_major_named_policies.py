import unittest

from fixtureharbor.audit import compare_receipts
from fixtureharbor.plan import execute_plan
from fixtureharbor.portable_cli import demo_inputs


class NamedPolicies(unittest.TestCase):
    def test_policy_matching_uses_suite_and_check_across_insertions_and_removals(self):
        scenario, cases, plan = demo_inputs()
        for suite in plan["suites"]:
            suite["min_steps"] = 1
        first = execute_plan(scenario, cases, plan)
        plan["suites"][0]["require_rule"] = "probe"
        second = execute_plan(scenario, cases, plan)
        for before, after, expected in (
            (first, second, "policy_added"),
            (second, first, "policy_removed"),
        ):
            with self.subTest(change=expected):
                policies = [
                    row
                    for row in compare_receipts(before, after)["steps"]
                    if row.get("kind") == "policy"
                ]
                by_key = {(row["suite"], row["check"]): row for row in policies}
                self.assertEqual(len(policies), 3)
                change = by_key[(plan["suites"][0]["name"], "require_rule")]
                self.assertEqual(change["change"], expected)
                self.assertFalse(change["comparable"])
                self.assertIsNone(change["new_failure"])
                self.assertTrue(
                    all(
                        by_key[(suite["name"], "min_steps")]["comparable"]
                        for suite in plan["suites"]
                    )
                )
                for row in policies:
                    self.assertFalse(
                        {"status_changed", "state_changed", "rule_changed", "step"}
                        & row.keys()
                    )
