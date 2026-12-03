import copy
import json
import unittest

from fixtureharbor.core import Invalid
from fixtureharbor.plan import execute_plan, validate_plan


def inputs():
    scenario = {
        "name": "synthetic",
        "states": ["ready", "done"],
        "initial": "ready",
        "rules": [
            {
                "id": "probe",
                "state": "ready",
                "next": "done",
                "when": {
                    "method": "GET",
                    "path": "/x",
                    "headers": {"X-Synthetic": "secret-value"},
                },
                "response": {"status": 200, "body": "secret-value"},
            }
        ],
    }
    cases = [
        {
            "name": "first",
            "steps": [
                {
                    "request": {
                        "method": "GET",
                        "path": "/x",
                        "headers": {"X-Synthetic": "secret-value"},
                    },
                    "expect": {"status": 200},
                }
            ],
        },
        {
            "name": "second",
            "steps": [
                {
                    "request": {
                        "method": "GET",
                        "path": "/x",
                        "headers": {"X-Synthetic": "secret-value"},
                    },
                    "expect": {"status": 200},
                }
            ],
        },
    ]
    plan = {"name": "checklist", "suites": [{"name": "all"}, {"name": "isolated"}]}
    return scenario, cases, plan


class Acceptance(unittest.TestCase):
    def test_behavior(self):
        scenario, cases, plan = inputs()
        from fixtureharbor.audit import compare_receipts, save_receipt

        before = save_receipt(execute_plan(scenario, cases, plan))
        scenario["rules"][0]["response"]["status"] = 500
        after = save_receipt(execute_plan(scenario, cases, plan))
        compare_receipts(before, after)
        from fixtureharbor.plan import digest

        after["payload"]["suites"][0]["cases"][0]["steps"][0]["state"] = "ready"
        after["sha256"] = digest(after["payload"])
        self.assertEqual(
            compare_receipts(before, after)["steps"][0]["state_changed"]["after"]["to"],
            "ready",
        )

    def test_boundary_and_immutability(self):
        scenario, cases, plan = inputs()
        original = copy.deepcopy((scenario, cases, plan))
        result = execute_plan(scenario, cases, plan)
        self.assertNotIn("secret-value", json.dumps(result))
        self.assertEqual((scenario, cases, plan), original)
        self.assertTrue(result["passed"])
        plan["suites"].append(copy.deepcopy(plan["suites"][0]))
        with self.assertRaises(Invalid):
            validate_plan(plan)
