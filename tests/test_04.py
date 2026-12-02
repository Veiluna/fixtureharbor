from tests.common import *


class Headers(unittest.TestCase):
    def test_names(self):
        s = sample()
        s["rules"][0]["when"]["headers"] = {"X-Region": "synthetic"}
        self.assertTrue(
            Engine(s).step(
                {
                    "method": "POST",
                    "path": "/orders",
                    "headers": {"x-region": "synthetic", "other": "ok"},
                }
            )["matched"]
        )
        with self.assertRaisesRegex(Invalid, "conflicting"):
            Engine(s).step(
                {
                    "method": "POST",
                    "path": "/orders",
                    "headers": {"X-A": "one", "x-a": "two"},
                }
            )
        s["rules"][0]["response"]["headers"] = {"X-A": "one", "x-a": "one"}
        with self.assertRaises(Invalid):
            validate(s)
