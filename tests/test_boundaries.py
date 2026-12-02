from tests.common import *


class ValidationBoundary(unittest.TestCase):
    def test_invalid_request_and_nonfinite(self):
        for request in [
            None,
            [],
            False,
            {"method": "POST", "path": "/orders", "body": float("inf")},
        ]:
            with self.subTest(request=request):
                with self.assertRaises(Invalid):
                    Engine(sample()).step(request)

    def test_wire_header_values(self):
        for headers in [
            {"Bad Name": "x"},
            {"X-Test": "bad\x01value"},
            {"X-Test": "currency \u20ac"},
            {"Content-Length": "4"},
        ]:
            s = sample()
            s["rules"][0]["response"]["headers"] = headers
            with self.subTest(headers=headers):
                with self.assertRaises(Invalid):
                    validate(s)

    def test_empty_response_semantics(self):
        for status in [204, 304]:
            s = sample()
            s["rules"][0]["response"]["status"] = status
            with self.assertRaisesRegex(Invalid, "body"):
                validate(s)


from fixtureharbor.runner import run_case


class RunnerBoundary(unittest.TestCase):
    def test_malformed_cases(self):
        for case in [
            {"name": "empty", "steps": []},
            {"name": "", "steps": [{}]},
            {"name": "missing", "steps": [{}]},
        ]:
            with self.subTest(case=case):
                with self.assertRaises(Invalid):
                    run_case(sample(), case)


from fixtureharbor.server import create_server
from fixtureharbor.store import Store
import threading, http.client, socket


class HttpBoundary(unittest.TestCase):
    def test_wire_and_origins(self):
        with tempfile.TemporaryDirectory() as d:
            db = Path(d) / "b.db"
            s = sample()
            s["rules"][0]["response"]["headers"] = {
                "content-type": "application/vnd.synthetic+json"
            }
            no = copy.deepcopy(s["rules"][0])
            no["id"] = "empty"
            no["when"]["path"] = "/empty"
            no["response"] = {"status": 204}
            s["rules"].append(no)
            st = Store(db)
            version = st.add(s)
            server = create_server(db, version, port=0)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                c = http.client.HTTPConnection(
                    "127.0.0.1", server.server_port, timeout=5
                )
                c.request("POST", "/orders")
                r = c.getresponse()
                self.assertEqual(r.status, 201)
                self.assertEqual(
                    len([h for h in r.getheaders() if h[0].lower() == "content-type"]),
                    1,
                )
                r.read()
                c.request("POST", "/empty")
                r = c.getresponse()
                self.assertEqual(r.status, 204)
                self.assertIsNone(r.getheader("Content-Length"))
                self.assertEqual(r.read(), b"")
                c.close()
                for headers in [
                    {"Host": "foreign.invalid"},
                    {"Origin": "null"},
                    {"Content-Length": "1048577"},
                ]:
                    c = http.client.HTTPConnection(
                        "127.0.0.1", server.server_port, timeout=5
                    )
                    c.request("POST", "/orders", headers=headers)
                    r = c.getresponse()
                    self.assertEqual(r.status, 400)
                    r.read()
                    c.close()
            finally:
                server.shutdown()
                server.server_close()
                thread.join()


class ApiBoundary(unittest.TestCase):
    def test_bad_workbench_payloads(self):
        with tempfile.TemporaryDirectory() as d:
            db = Path(d) / "b.db"
            st = Store(db)
            server = create_server(db, st.add(sample()), port=0)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                for body in ["{}", "[]", "null", "false", "{bad"]:
                    c = http.client.HTTPConnection(
                        "127.0.0.1", server.server_port, timeout=5
                    )
                    c.request("POST", "/__fixtureharbor/scenario", body=body)
                    r = c.getresponse()
                    self.assertEqual(r.status, 400)
                    self.assertIn("error", json.loads(r.read()))
                    c.close()
            finally:
                server.shutdown()
                server.server_close()
                thread.join()


from fixtureharbor.environment import resolve


class ExplicitBoundary(unittest.TestCase):
    def test_match_resolves_request(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            s = sample()
            s["rules"][0]["when"]["body"] = {"id": "${id}"}
            for name, value in [
                ("s", s),
                ("r", {"method": "POST", "path": "/orders", "body": {"id": "${id}"}}),
                ("env", {"id": "demo"}),
            ]:
                (p / name).write_text(json.dumps(value))
            r = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "fixtureharbor",
                    "match",
                    str(p / "s"),
                    str(p / "r"),
                    "--env",
                    str(p / "env"),
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertTrue(json.loads(r.stdout)["matched"])


from fixtureharbor.runner import run_suite


class TableEnvironmentBoundary(unittest.TestCase):
    def test_rows_and_explicit_environment(self):
        s = sample()
        s["rules"][0]["when"]["body"] = {"sku": "${sku}", "region": "${region}"}
        c = [
            {
                "name": "table",
                "rows": [{"sku": "mug"}, {"sku": "book"}],
                "steps": [
                    {
                        "request": {
                            "method": "POST",
                            "path": "/orders",
                            "body": {"sku": "${sku}", "region": "${region}"},
                        },
                        "expect": {"status": 201},
                    }
                ],
            }
        ]
        self.assertTrue(run_suite(s, c, {"region": "SYN"})["passed"])


from fixtureharbor.reporting import junit
import xml.etree.ElementTree as ET


class XmlBoundary(unittest.TestCase):
    def test_control_character_names(self):
        c = [
            {
                "name": "control\x00name",
                "steps": [{"request": {"method": "POST", "path": "/orders"}}],
            }
        ]
        self.assertEqual(
            ET.fromstring(junit(run_suite(sample(), c))).attrib["tests"], "1"
        )


from fixtureharbor.bundle import freeze, replay
import zipfile


class BundleBoundary(unittest.TestCase):
    def test_invalid_manifest_and_duplicate(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "bad.fhb"
            with zipfile.ZipFile(p, "w") as z:
                for name in [
                    "scenario.json",
                    "environment.json",
                    "cases.json",
                    "manifest.json",
                ]:
                    z.writestr(name, "[]")
            with self.assertRaises(Invalid):
                replay(p)

    def test_table_environment_bundle(self):
        with tempfile.TemporaryDirectory() as d:
            s = sample()
            s["rules"][0]["when"]["body"] = {"sku": "${sku}", "region": "${region}"}
            c = [
                {
                    "name": "table",
                    "rows": [{"sku": "mug"}, {"sku": "book"}],
                    "steps": [
                        {
                            "request": {
                                "method": "POST",
                                "path": "/orders",
                                "body": {"sku": "${sku}", "region": "${region}"},
                            },
                            "expect": {"status": 201},
                        }
                    ],
                }
            ]
            p = Path(d) / "table.fhb"
            freeze(p, s, {"region": "SYN"}, c)
            self.assertTrue(replay(p)["passed"])
