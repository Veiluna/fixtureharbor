from tests.common import *
from fixtureharbor.runner import run_suite


class Coverage(unittest.TestCase):
    def test_hits_and_misses(self):
        case = {
            "name": "coverage",
            "steps": [
                {"request": {"method": "POST", "path": "/orders"}},
                {"request": {"method": "GET", "path": "/none"}},
            ],
        }
        c = run_suite(sample(), [case])["coverage"]
        self.assertEqual(c["rules"][0]["hits"], 1)
        self.assertEqual(len(c["misses"]), 1)
        self.assertEqual(c["transitions"][0]["rule"], "create")
