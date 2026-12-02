import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.common import sample
from fixtureharbor.store import Store


class AtomicSessionCLI(unittest.TestCase):
    def test_failed_first_request_leaves_id_available_to_another_version(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            database = root / "history.db"
            request = root / "request.json"
            request.write_text('{"method":"POST","path":"/orders"}', encoding="utf-8")
            store = Store(database)
            scenario = sample()
            good = store.add(scenario)
            scenario["rules"].append(dict(scenario["rules"][0], id="ambiguous"))
            ambiguous = store.add(scenario)
            errors = [
                (["--request", str(request)], "--key"),
                (
                    ["--request", str(root / "missing.json"), "--key", "once"],
                    "missing.json",
                ),
                (["--request", str(request), "--key", "once"], "ambiguous"),
            ]
            for i, (args, diagnostic) in enumerate(errors):
                with self.subTest(diagnostic=diagnostic):

                    def invoke(version, options):
                        return subprocess.run(
                            [
                                sys.executable,
                                "-B",
                                "-m",
                                "fixtureharbor",
                                "session",
                                version,
                                str(i),
                                "--db",
                                str(database),
                                *options,
                            ],
                            capture_output=True,
                        )

                    result = invoke(ambiguous, args)
                    self.assertEqual(result.returncode, 2, result.stdout)
                    self.assertIn(diagnostic, json.loads(result.stdout)["error"])
                    options = ["--request", str(request), "--key", "once"]
                    ok = invoke(good, options)
                    self.assertEqual(ok.returncode, 0, ok.stdout)
                    self.assertTrue(json.loads(ok.stdout)["matched"])
                    self.assertEqual(
                        json.loads(invoke(good, options).stdout), json.loads(ok.stdout)
                    )
