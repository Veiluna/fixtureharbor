from tests.common import *
from fixtureharbor.environment import resolve
import os


class Environment(unittest.TestCase):
    def test_explicit_values(self):
        self.assertEqual(
            resolve(
                {"x": "${total}", "y": "order-${id}"}, {"total": False, "id": "demo"}
            ),
            {"x": False, "y": "order-demo"},
        )
        with self.assertRaisesRegex(Invalid, "undefined"):
            resolve("${PATH}", {})
        with self.assertRaisesRegex(Invalid, "embedded"):
            resolve("x${n}", {"n": 4})
        s = sample()
        s["rules"][0]["response"]["body"]["total"] = "${amount}"
        self.assertEqual(
            Engine(resolve(s, {"amount": 55})).step(
                {"method": "POST", "path": "/orders"}
            )["response"]["body"]["total"],
            55,
        )
