import unittest

from fixtureharbor.audit import compare_receipts, save_receipt
from fixtureharbor.core import Invalid
from fixtureharbor.plan import digest, execute_plan
from fixtureharbor.portable_cli import demo_inputs


class ReceiptBoundaries(unittest.TestCase):
    def test_empty_rechecksummed_artifact_is_invalid(self):
        before = save_receipt(execute_plan(*demo_inputs()))
        after = {"payload": {"format": "fixtureharbor-receipt/1", "suites": []}}
        after["sha256"] = digest(after["payload"])
        with self.assertRaises(Invalid):
            compare_receipts(before, after)

    def test_suite_policy_failure_is_compared_even_when_steps_pass(self):
        scenario, cases, plan = demo_inputs()
        plan["suites"][0]["require_rule"] = "probe"
        before = save_receipt(execute_plan(scenario, cases, plan))
        scenario["rules"][0]["id"] = "replacement"
        after = save_receipt(execute_plan(scenario, cases, plan))
        changes = compare_receipts(before, after)["steps"]
        policies = [row for row in changes if row["case"] == ""]
        self.assertEqual(len(policies), 1)
        self.assertTrue(policies[0]["new_failure"])
        self.assertFalse(any(row["new_failure"] for row in changes if row["case"]))
