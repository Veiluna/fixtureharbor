import copy
import unittest

from fixtureharbor.audit import compare_receipts
from fixtureharbor.plan import execute_plan
from fixtureharbor.portable_cli import demo_inputs


class RequestIdentity(unittest.TestCase):
    def test_legacy_native_report_has_unknown_step_identity_and_trustworthy_counts(
        self,
    ):
        report = execute_plan(*demo_inputs())
        report.pop("integrity_sha256")
        for suite in report["suites"]:
            for case in suite["cases"]:
                for step in case["steps"]:
                    for field in ("request_prefix_sha256", "kind", "state_before"):
                        step.pop(field)
        result = compare_receipts(report, report)
        self.assertTrue(all(not r["comparable"] for r in result["steps"]))
        self.assertTrue(all(r["new_failure"] is None for r in result["steps"]))
        self.assertEqual(result["suite_counts"][0]["before"]["failed_steps"], 0)
        self.assertEqual(
            result["suite_counts"][0]["before"]["request_identity_known_steps"], 0
        )

    def test_changed_request_prefix_makes_later_step_incomparable(self):
        scenario, cases, plan = demo_inputs()
        cases[0]["steps"].append(copy.deepcopy(cases[0]["steps"][0]))
        before = execute_plan(scenario, cases, plan)
        cases[0]["steps"][0]["request"]["path"] = "/changed"
        after = execute_plan(scenario, cases, plan)
        rows = compare_receipts(before, after)["steps"]
        self.assertTrue(all(not row["comparable"] for row in rows))
        self.assertTrue(all(row["new_failure"] is None for row in rows))

    def test_changed_assertion_is_not_a_same_basis_regression(self):
        scenario, cases, plan = demo_inputs()
        before = execute_plan(scenario, cases, plan)
        cases[0]["steps"][0]["expect"]["status"] = 500
        after = execute_plan(scenario, cases, plan)
        self.assertTrue(
            all(
                not row["comparable"]
                for row in compare_receipts(before, after)["steps"]
            )
        )

    def test_policy_rows_do_not_report_http_response_fields(self):
        scenario, cases, plan = demo_inputs()
        plan["suites"][0]["require_rule"] = "probe"
        before = execute_plan(scenario, cases, plan)
        scenario["rules"][0]["id"] = "replacement"
        after = execute_plan(scenario, cases, plan)
        row = next(
            r for r in compare_receipts(before, after)["steps"] if r["kind"] == "policy"
        )
        self.assertTrue(row["new_failure"])
        for field in ("status_changed", "rule_changed", "state_changed"):
            self.assertNotIn(field, row)
