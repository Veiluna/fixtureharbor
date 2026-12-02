from tests.common import *
from fixtureharbor.server import create_server
from fixtureharbor.store import Store
import threading, http.client


class RawWorkbenchReview(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = Path(self.temp.name) / "test.db"
        self.store = Store(self.db)
        self.version = self.store.add(sample())
        self.server = create_server(self.db, self.version, port=0)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        self.temp.cleanup()

    def api(self, path, payload):
        c = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=5)
        c.request("POST", "/__fixtureharbor/" + path, body=json.dumps(payload).encode())
        response = c.getresponse()
        value = json.loads(response.read())
        c.close()
        return response.status, value

    def test_duplicate_source_rejected(self):
        status, value = self.api(
            "import", {"source": '{"name":"first","name":"last","rules":[]}'}
        )
        self.assertEqual(status, 400)
        self.assertIn("duplicate JSON key", value["error"])

    def test_lossless_loaded_source(self):
        s = sample()
        s["rules"][0]["response"]["body"] = {"large": 9007199254740993, "number": 0.0}
        status, value = self.api("import", {"source": json.dumps(s)})
        self.assertEqual(status, 200, value)
        status, value = self.api("scenario", {"version": value["version"]})
        self.assertEqual(status, 200)
        self.assertIn("9007199254740993", value["source"])
        self.assertIn("0.0", value["source"])

    def test_lossless_cases_and_backend_prefix(self):
        s = sample()
        s["rules"][0]["response"]["body"] = {"large": 9007199254740993, "number": 0.0}
        version = self.store.add(s)
        case = {
            "name": "precision",
            "steps": [
                {
                    "request": {"method": "POST", "path": "/orders"},
                    "expect": {"body": {"large": 9007199254740993, "number": 0.0}},
                },
                {
                    "request": {"method": "GET", "path": "/none"},
                    "expect": {"status": 404},
                },
            ],
        }
        payload = {"version": version, "case_source": json.dumps(case), "limit": 1}
        status, value = self.api("run", payload)
        self.assertEqual(status, 200, value)
        self.assertTrue(value["passed"])
        self.assertEqual(len(value["steps"]), 1)
        self.assertEqual(value["total_steps"], 2)
        self.assertIn("9007199254740993", value["steps"][0]["expected_text"])
        self.assertIn("0.0", value["steps"][0]["actual_text"])
        case["steps"][0]["expect"]["body"]["number"] = 0
        payload["case_source"] = json.dumps(case)
        status, value = self.api("run", payload)
        self.assertEqual(status, 200, value)
        self.assertFalse(value["passed"])
        payload["case_source"] = (
            '{"name":"duplicate","name":"silently changed","steps":[]}'
        )
        status, value = self.api("run", payload)
        self.assertEqual(status, 400)
        self.assertIn("duplicate JSON key", value["error"])

    def test_report_resolves_explicit_values_once(self):
        s = sample()
        s["rules"][0]["response"]["body"] = "${value}"
        version = self.store.add(s)
        case = {
            "name": "single expansion",
            "steps": [
                {
                    "request": {"method": "POST", "path": "/orders"},
                    "expect": {"body": "${value}"},
                }
            ],
        }
        payload = {
            "version": version,
            "case_source": json.dumps(case),
            "environment_source": json.dumps({"value": "literal ${missing}"}),
        }
        status, result = self.api("run", payload)
        self.assertEqual(status, 200, result)
        self.assertTrue(result["passed"])
        status, report = self.api("report", payload)
        self.assertEqual(status, 200, report)
        self.assertIn("FixtureHarbor / PASS", report["html"])
        self.assertIn("${missing}", report["html"])
