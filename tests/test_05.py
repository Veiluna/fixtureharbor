from tests.common import *


class States(unittest.TestCase):
    def test_transition_and_miss(self):
        s = sample()
        s.update(states=["new", "paid"], initial="new")
        s["rules"][0].update(state="new", next="paid")
        e = Engine(s)
        miss = e.step({"method": "GET", "path": "/none"})
        self.assertEqual(miss["state"], "new")
        self.assertEqual(e.step({"method": "POST", "path": "/orders"})["state"], "paid")
        self.assertFalse(e.step({"method": "POST", "path": "/orders"})["matched"])
        s["rules"][0]["next"] = "unknown"
        with self.assertRaises(Invalid):
            validate(s)
