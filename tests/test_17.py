from tests.common import *
from fixtureharbor.reporting import junit
from fixtureharbor.runner import run_suite
import xml.etree.ElementTree as ET


class CI(unittest.TestCase):
    def test_junit_and_exit_codes(self):
        c = {
            "name": "case <&>",
            "steps": [
                {
                    "request": {"method": "POST", "path": "/orders"},
                    "expect": {"status": 200},
                }
            ],
        }
        root = ET.fromstring(junit(run_suite(sample(), [c])))
        self.assertEqual(root.attrib["failures"], "1")
        self.assertEqual(root.find("testcase").attrib["name"], "case <&>")
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / "s").write_text(json.dumps(sample()))
            (p / "c").write_text(json.dumps([c]))
            command = [
                sys.executable,
                "-m",
                "fixtureharbor",
                "run",
                str(p / "s"),
                str(p / "c"),
            ]
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 1)
            c["steps"][0]["expect"]["status"] = 201
            (p / "c").write_text(json.dumps([c]))
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 0)
            (p / "s").write_text("{}")
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 2)
