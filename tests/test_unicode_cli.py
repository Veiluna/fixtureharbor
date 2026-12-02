import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.common import sample


class UnicodeCLI(unittest.TestCase):
    def invoke(self, *args, code=0):
        result = subprocess.run(
            [sys.executable, "-B", "-m", "fixtureharbor", *map(str, args)],
            env=dict(os.environ, PYTHONIOENCODING="ascii:strict"),
            capture_output=True,
        )
        self.assertEqual(result.stderr, b"")
        self.assertEqual(result.returncode, code, result.stdout)
        return json.loads(result.stdout.decode("ascii"))

    def test_valid_unicode_and_diagnostic_on_ascii_console(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "scenario.json"
            scenario = sample()
            scenario["name"] = "\u620f\U0001f30a"
            path.write_text(json.dumps(scenario), encoding="utf-8")
            self.assertEqual(self.invoke("validate", path)["name"], scenario["name"])
            path.write_text(r'{"\ud800":1,"\ud800":2}', encoding="utf-8")
            self.assertIn("error", self.invoke("validate", path, code=2))

    def test_reject_surrogate_in_nested_values_and_keys(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "scenario.json"
            for body in [{"deep": ["\ud800"]}, {"\udfff": True}]:
                scenario = sample()
                scenario["rules"][0]["response"]["body"] = body
                path.write_text(json.dumps(scenario), encoding="utf-8")
                self.assertIn(
                    "surrogate", self.invoke("validate", path, code=2)["error"]
                )

    def test_report_creation_tracks_exit_status(self):
        import xml.etree.ElementTree as ET

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            scenario = root / "scenario.json"
            scenario.write_text(json.dumps(sample()), encoding="utf-8")
            cases = root / "cases.json"
            junit = root / "result.xml"
            args = ["run", scenario, cases, "--junit", junit]
            html = root / "result.html"
            args.extend(["--html", html])
            case = {
                "name": "合约🌊",
                "steps": [{"request": {"method": "POST", "path": "/orders"}}],
            }
            cases.write_text(json.dumps([case]), encoding="utf-8")
            result = self.invoke(*args)
            self.assertEqual(result["cases"][0]["name"], case["name"])
            self.assertEqual(
                ET.parse(junit).find("testcase").attrib["name"], case["name"]
            )
            junit.unlink()
            self.assertIn(case["name"], html.read_text(encoding="utf-8"))
            html.unlink()
            case["name"] += "\udfff"
            cases.write_text(json.dumps([case]), encoding="utf-8")
            self.assertIn("surrogate", self.invoke(*args, code=2)["error"])
            self.assertFalse(junit.exists())
            self.assertFalse(html.exists())
