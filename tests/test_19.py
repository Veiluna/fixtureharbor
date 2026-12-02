from tests.common import *
from fixtureharbor.bundle import freeze, replay, inspect_bundle
import zipfile


class FrozenBundle(unittest.TestCase):
    def test_portable_and_tampered(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            c = [
                {
                    "name": "bundle",
                    "steps": [
                        {
                            "request": {"method": "POST", "path": "/orders"},
                            "expect": {"status": 201},
                        }
                    ],
                }
            ]
            freeze(p / "a.fhb", sample(), {}, c)
            freeze(p / "b.fhb", sample(), {}, c)
            self.assertEqual((p / "a.fhb").read_bytes(), (p / "b.fhb").read_bytes())
            self.assertTrue(replay(p / "a.fhb")["passed"])
            with zipfile.ZipFile(p / "a.fhb") as z:
                content = {n: z.read(n) for n in z.namelist()}
            content["scenario.json"] = content["scenario.json"].replace(b"42", b"43")
            with zipfile.ZipFile(p / "bad.fhb", "w") as z:
                for n, v in content.items():
                    z.writestr(n, v)
            with self.assertRaisesRegex(Invalid, "SHA256"):
                replay(p / "bad.fhb")
