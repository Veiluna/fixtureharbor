import copy
import unittest

from fixtureharbor.analysis import analyze
from fixtureharbor.core import Invalid


class Acceptance(unittest.TestCase):
    def test_behavior_and_boundary(self):
        scenario = {
            "name": "synthetic",
            "states": ["ready", "done", "unused"],
            "initial": "ready",
            "rules": [
                {
                    "id": "a",
                    "state": "ready",
                    "next": "done",
                    "when": {
                        "method": "get",
                        "path": "/x",
                        "body": None,
                        "headers": {"X-Synthetic": "secret-value"},
                        "query": {"tag": ["secret-value"]},
                    },
                    "response": {"status": 200},
                },
                {
                    "id": "b",
                    "priority": 5,
                    "when": {"method": "GET", "path": "/x"},
                    "response": {"status": 200},
                },
                {
                    "id": "c",
                    "state": "ready",
                    "when": {"method": "POST", "path": "/y"},
                    "response": {"status": 201},
                },
            ],
        }
        cases = [
            {
                "name": "local",
                "steps": [
                    {
                        "request": {"method": "POST", "path": "/y"},
                        "expect": {"rule": "c"},
                    }
                ],
            }
        ]
        original = copy.deepcopy(scenario)
        data = analyze(scenario, "case-coverage", cases=cases)["data"]
        self.assertEqual(data["hit"], ["c"])
        self.assertEqual(data["unhit"], ["a", "b"])
        self.assertEqual(data["miss_count"], 0)
        with self.assertRaises(Invalid):
            analyze(scenario, "case-coverage", cases=[])
        self.assertEqual(scenario, original)

    def test_invalid_scenario(self):
        with self.assertRaises(Invalid):
            analyze({"name": "invalid", "rules": []}, "case-coverage")

    def test_explicit_table_templates(self):
        scenario = {
            "name": "row template",
            "rules": [
                {
                    "id": "${rid}",
                    "when": {"method": "GET", "path": "/x"},
                    "response": {"status": "${code}"},
                }
            ],
        }
        cases = [
            {
                "name": "two rows",
                "rows": [{"rid": "one", "code": 200}, {"rid": "two", "code": 201}],
                "steps": [{"request": {"method": "GET", "path": "/x"}}],
            }
        ]
        result = analyze(scenario, "case-coverage", cases=cases)["data"]
        self.assertEqual(
            (
                result["catalog_rules"],
                len(result["hit"]),
                result["declared_rule_templates"],
            ),
            (2, 2, 1),
        )
