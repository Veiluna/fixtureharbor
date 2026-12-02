from tests.common import *
from fixtureharbor.runner import run_case


class NonfiniteReview(unittest.TestCase):
    def test_overflow_rejected(self):
        for text in ["1e999", "-1e999", '{"nested":[1e999]}']:
            with self.assertRaises(Invalid):
                loads(text)

    def test_programmatic_expectation(self):
        c = {
            "name": "overflow",
            "steps": [
                {
                    "request": {"method": "POST", "path": "/orders"},
                    "expect": {"body": float("inf")},
                }
            ],
        }
        with self.assertRaises(Invalid):
            run_case(sample(), c)

    def test_cli_structured_exit2(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / "s").write_text(json.dumps(sample()))
            (p / "c").write_text(
                '[{"name":"overflow","steps":[{"request":{"method":"POST","path":"/orders"},"expect":{"body":1e999}}]}]'
            )
            r = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "fixtureharbor",
                    "run",
                    str(p / "s"),
                    str(p / "c"),
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertIn("error", json.loads(r.stdout))
            self.assertNotIn("Traceback", r.stderr)
