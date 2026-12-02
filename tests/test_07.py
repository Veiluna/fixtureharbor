from tests.common import *


class Priorities(unittest.TestCase):
    def test_tie_does_not_advance(self):
        s = sample()
        b = copy.deepcopy(s["rules"][0])
        b["id"] = "other"
        s["rules"].append(b)
        e = Engine(s)
        with self.assertRaisesRegex(Invalid, "ambiguous rules: create, other"):
            e.step({"method": "POST", "path": "/orders"})
        self.assertEqual(e.state, "default")
        b["priority"] = 2
        self.assertEqual(
            Engine(s).step({"method": "POST", "path": "/orders"})["rule"], "other"
        )
