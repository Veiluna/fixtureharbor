from tests.common import *


class JsonValues(unittest.TestCase):
    def test_strict(self):
        for value in [None, False, 0, 0.0, "0", [], {}]:
            s = sample()
            s["rules"][0]["when"]["body"] = {"value": value}
            e = Engine(s)
            for actual in [None, False, 0, 0.0, "0", [], {}]:
                self.assertEqual(
                    e.step(
                        {"method": "POST", "path": "/orders", "body": {"value": actual}}
                    )["matched"],
                    type(value) == type(actual) and value == actual,
                )
            self.assertFalse(
                e.step({"method": "POST", "path": "/orders", "body": {}})["matched"]
            )

    def test_missing_null(self):
        s = sample()
        s["rules"][0]["when"]["body"] = None
        self.assertFalse(
            Engine(s).step({"method": "POST", "path": "/orders"})["matched"]
        )
