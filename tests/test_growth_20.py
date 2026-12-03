import copy
import json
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
        data = analyze(scenario, "handoff", cases=cases)["data"]
        self.assertEqual(len(data["scenario_sha256"]), 64)
        self.assertNotIn("secret-value", json.dumps(data))
        self.assertFalse(data["raw_bodies_included"])
        self.assertEqual(data, analyze(scenario, "handoff", cases=cases)["data"])
        self.assertEqual(scenario, original)

    def test_invalid_scenario(self):
        with self.assertRaises(Invalid):
            analyze({"name": "invalid", "rules": []}, "handoff")
