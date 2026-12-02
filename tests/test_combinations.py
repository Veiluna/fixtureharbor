from tests.common import *
from fixtureharbor.runner import run_suite


class EmptyBatch(unittest.TestCase):
    def test_no_vacuous_green(self):
        with self.assertRaisesRegex(Invalid, "nonempty"):
            run_suite(sample(), [])


class ResolvedCoverage(unittest.TestCase):
    def test_row_rule_id_and_unhit_catalog(self):
        s = sample()
        s["rules"][0]["id"] = "${sku}"
        s["rules"].append(
            {
                "id": "unused",
                "when": {"method": "GET", "path": "/unused"},
                "response": {"status": 200},
            }
        )
        c = [
            {
                "name": "row ids",
                "rows": [{"sku": "mug"}, {"sku": "book"}],
                "steps": [
                    {
                        "request": {"method": "POST", "path": "/orders"},
                        "expect": {"status": 201},
                    }
                ],
            }
        ]
        report = run_suite(s, c)["coverage"]
        self.assertEqual(report["unhit"], ["unused"])
        self.assertEqual(
            {r["id"]: r["hits"] for r in report["rules"]},
            {"mug": 1, "book": 1, "unused": 0},
        )
