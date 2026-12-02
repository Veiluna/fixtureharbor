from tests.common import *
from fixtureharbor.trace import trace


class RegressionTrace(unittest.TestCase):
    def test_first_response_and_state(self):
        a = sample()
        b = copy.deepcopy(a)
        b["rules"][0]["response"]["body"]["total"] = 43
        c = [
            {
                "name": "order",
                "steps": [
                    {"request": {"method": "GET", "path": "/none"}},
                    {"request": {"method": "POST", "path": "/orders"}},
                ],
            }
        ]
        r = trace([a, a, b], c, ["base", "same", "changed"])
        self.assertEqual(r["first_deviating_version"], "changed")
        self.assertEqual(r["versions"][1]["first_deviation"]["step"], 2)
        b = copy.deepcopy(a)
        b.update(states=["default", "done"])
        b["rules"][0]["next"] = "done"
        self.assertEqual(
            trace([a, b], c)["versions"][0]["first_deviation"]["actual"]["state"],
            "done",
        )

    def test_converging_transitions_retain_different_start_states(self):
        base = sample()
        base.update(states=["east", "west", "done"], initial="east")
        base["rules"][0]["next"] = "done"
        other = dict(base, initial="west")
        cases = [
            {
                "name": "converge",
                "steps": [{"request": {"method": "POST", "path": "/orders"}}],
            }
        ]
        result = trace([base, other], cases, ["left", "right"])
        self.assertEqual(result["first_deviating_version"], "right")
        delta = result["versions"][0]["first_deviation"]
        self.assertEqual(delta["step"], 1)
        self.assertEqual(
            (delta["baseline"]["state_before"], delta["actual"]["state_before"]),
            ("east", "west"),
        )
        self.assertEqual(delta["baseline"]["state"], delta["actual"]["state"])
