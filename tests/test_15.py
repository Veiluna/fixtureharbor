from tests.common import *
from fixtureharbor.compare import compare


class VersionComparison(unittest.TestCase):
    def test_response_transition_and_missing(self):
        a = sample()
        b = copy.deepcopy(a)
        b["rules"][0]["response"]["body"]["total"] = False
        r = compare(a, b)
        self.assertFalse(r["equal"])
        self.assertEqual(r["rules"][0]["fields"][0]["field"], "response")
        self.assertTrue(compare(a, a)["equal"])
        b["rules"][0]["next"] = "default"
        self.assertIn("next", [x["field"] for x in compare(a, b)["rules"][0]["fields"]])
