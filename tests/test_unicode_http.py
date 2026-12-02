import http.client
import json
import tempfile
import threading
import unittest
from pathlib import Path

from fixtureharbor.store import Store
from fixtureharbor.server import create_server
from tests.common import sample


class UnicodeHTTP(unittest.TestCase):
    def test_invalid_body_gets_json_error_and_later_request_still_succeeds(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "http.db"
            scenario = sample()
            scenario["rules"][0]["response"]["body"] = "合约🌊"
            version = Store(path).add(scenario)
            server = create_server(path, version, port=0)
            worker = threading.Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:

                def post(route, raw):
                    conn = http.client.HTTPConnection(
                        "127.0.0.1", server.server_port, timeout=5
                    )
                    try:
                        conn.request("POST", route, body=raw)
                        response = conn.getresponse()
                        return response.status, json.loads(response.read())
                    finally:
                        conn.close()

                for raw in [rb'{"\ud800":1,"\ud800":2}', rb'["\udfff"]']:
                    status, value = post("/orders", raw)
                    self.assertEqual(status, 400)
                    self.assertIn("error", value)
                self.assertEqual(post("/orders", b"{}"), (201, "合约🌊"))
                case = {
                    "name": "合约🌊",
                    "steps": [{"request": {"method": "POST", "path": "/orders"}}],
                }
                payload = {"version": version, "case": case}
                route = "/__fixtureharbor/report"
                code, result = post(route, json.dumps(payload).encode())
                self.assertEqual(code, 200)
                self.assertIn(case["name"], result["html"])
                case["name"] += chr(0xDFFF)
                code, result = post(route, json.dumps(payload).encode())
                self.assertEqual(code, 400)
                self.assertIn("surrogate", result["error"])
            finally:
                server.shutdown()
                server.server_close()
                worker.join()
