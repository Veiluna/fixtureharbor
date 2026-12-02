from tests.common import *
from fixtureharbor.runner import run_case, run_suite


class Cases(unittest.TestCase):
    def test_evidence(self):
        case = {
            "name": "order",
            "steps": [
                {
                    "request": {"method": "POST", "path": "/orders"},
                    "expect": {"status": 200, "body": {"id": "wrong"}},
                }
            ],
        }
        r = run_case(sample(), case)
        self.assertFalse(r["passed"])
        self.assertEqual(
            r["steps"][0]["failures"][0],
            {"field": "status", "expected": 200, "actual": 201, "missing": False},
        )
        self.assertEqual(len(r["steps"][0]["failures"]), 2)

    def test_suite_isolation(self):
        s = sample()
        s.update(states=["new", "paid"])
        s["rules"][0].update(state="new", next="paid")
        c = {
            "name": "new order",
            "steps": [
                {
                    "request": {"method": "POST", "path": "/orders"},
                    "expect": {"status": 201, "state": "paid"},
                }
            ],
        }
        self.assertTrue(run_suite(s, [c, c])["passed"])
