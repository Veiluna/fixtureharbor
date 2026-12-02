from tests.common import *


class Queries(unittest.TestCase):
    def test_repeats(self):
        s = sample()
        s["rules"][0]["when"]["query"] = {"tag": ["red", "blue"], "blank": [""]}
        e = Engine(s)
        self.assertTrue(
            e.step(
                {
                    "method": "POST",
                    "path": "/orders",
                    "query": {"blank": [""], "tag": ["red", "blue"]},
                }
            )["matched"]
        )
        self.assertFalse(
            e.step(
                {
                    "method": "POST",
                    "path": "/orders",
                    "query": {"tag": ["blue", "red"], "blank": [""]},
                }
            )["matched"]
        )
        with self.assertRaises(Invalid):
            e.step({"method": "POST", "path": "/orders", "query": {"tag": "red"}})
