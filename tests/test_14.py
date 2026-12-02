from tests.common import *
from fixtureharbor.runner import run_suite


class TableCases(unittest.TestCase):
    def test_independent_rows(self):
        s = sample()
        s.update(states=["new", "done"])
        s["rules"][0].update(state="new", next="done")
        s["rules"][0]["when"]["body"] = {"sku": "${sku}"}
        cases = [
            {
                "name": "table order",
                "rows": [{"sku": "red"}, {"sku": "blue"}],
                "steps": [
                    {
                        "request": {
                            "method": "POST",
                            "path": "/orders",
                            "body": {"sku": "${sku}"},
                        },
                        "expect": {"status": 201, "state": "done"},
                    }
                ],
            }
        ]
        r = run_suite(s, cases)
        self.assertTrue(r["passed"])
        self.assertEqual(len(r["cases"]), 2)
        self.assertEqual(r["cases"][1]["steps"][0]["actual"]["state_before"], "new")
