from tests.common import *
from fixtureharbor.bundle import freeze, replay
from unittest.mock import patch


class FreezeReview(unittest.TestCase):
    def test_limit_rejected_before_creating_output(self):
        with tempfile.TemporaryDirectory() as d:
            target = Path(d) / "large.fhb"
            s = sample()
            s["rules"][0]["response"]["body"] = "x" * 1024
            c = [
                {
                    "name": "case",
                    "steps": [{"request": {"method": "POST", "path": "/orders"}}],
                }
            ]
            with patch("fixtureharbor.bundle.LIMIT", 1024):
                with self.assertRaisesRegex(Invalid, "limit"):
                    freeze(target, s, {}, c)
            self.assertFalse(target.exists())

    def test_existing_freeze_destination_is_untouched(self):
        with tempfile.TemporaryDirectory() as d:
            target = Path(d) / "input.json"
            target.write_bytes(b"keep")
            with self.assertRaises(Invalid):
                freeze(
                    target,
                    sample(),
                    {},
                    [
                        {
                            "name": "case",
                            "steps": [
                                {"request": {"method": "POST", "path": "/orders"}}
                            ],
                        }
                    ],
                )
            self.assertEqual(target.read_bytes(), b"keep")
