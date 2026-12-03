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
        data = analyze(scenario, "terminal-states", cases=cases)["data"]
        self.assertEqual(data["terminal"], [])
        self.assertEqual(data["self_loop_only"], ["done", "unused"])
        changed = copy.deepcopy(scenario)
        changed["rules"].pop(1)
        self.assertIn("done", analyze(changed, "terminal-states")["data"]["terminal"])
        self.assertEqual(scenario, original)

    def test_invalid_scenario(self):
        with self.assertRaises(Invalid):
            analyze({"name": "invalid", "rules": []}, "terminal-states")
