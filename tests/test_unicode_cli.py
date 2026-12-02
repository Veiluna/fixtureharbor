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
