from tests.common import *


class Declarative(unittest.TestCase):
    def test_match_and_miss(self):
        e = Engine(sample())
        self.assertEqual(
            e.step({"method": "POST", "path": "/orders"})["response"]["status"], 201
        )
        self.assertFalse(e.step({"method": "GET", "path": "/unknown"})["matched"])

    def test_validation(self):
        for text in ['{"x":1,"x":2}', "NaN"]:
            with self.assertRaises(Invalid):
                loads(text)
        s = sample()
        s["rules"] *= 2
        with self.assertRaises(Invalid):
            validate(s)

    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / "s.json").write_text(json.dumps(sample()))
            (p / "r.json").write_text('{"method":"POST","path":"/orders"}')
            result = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "fixtureharbor",
                    "match",
                    str(p / "s.json"),
                    str(p / "r.json"),
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(json.loads(result.stdout)["rule"], "create")
