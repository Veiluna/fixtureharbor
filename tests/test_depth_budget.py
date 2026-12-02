import http.client
import json
import tempfile
import threading
import unittest
from pathlib import Path

from fixtureharbor.core import Invalid, canonical
from fixtureharbor.server import create_server
from fixtureharbor.store import Store


def nest(level):
    value = "leaf"
    for _ in range(level):
        value = [value]
    return value


def scenario(depth):
    return {
        "name": "boundary",
        "rules": [
            {
                "id": "go",
                "when": {"method": "POST", "path": "/go"},
                "response": {"status": 200, "body": nest(depth - 4)},
            }
        ],
    }


def case(depth):
    return {
        "name": "max case",
        "steps": [
            {"request": {"method": "POST", "path": "/go", "body": nest(depth - 4)}}
        ],
    }


class DepthBudget(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        self.store = Store(self.directory / "test.db")
        self.version = self.store.add(scenario(128))
        self.server = create_server(self.store.path, self.version, port=0)
        thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def post(self, path, payload, headers=None):
        conn = http.client.HTTPConnection(
            "127.0.0.1", self.server.server_port, timeout=5
        )
        try:
            conn.request(
                "POST", path, body=json.dumps(payload).encode(), headers=headers or {}
            )
            response = conn.getresponse()
            return response.status, json.loads(response.read())
        finally:
            conn.close()

    def test_real_workbench_returns_deep_scenario_evidence(self):
        for depth in (127, 128, 129):
            status, value = self.post(
                "/__fixtureharbor/import", {"source": json.dumps(scenario(depth))}
            )
            if depth == 129:
                self.assertEqual(status, 400)
                self.assertIn("error", value)
                continue
            self.assertEqual(status, 200, value)
            status, result = self.post(
                "/__fixtureharbor/run",
                {"version": value["version"], "case_source": json.dumps(case(5))},
            )
            self.assertEqual(status, 200, result.get("error"))
            self.assertEqual(
                result["steps"][0]["actual"]["response"]["body"], nest(depth - 4)
            )

    def test_mock_body_and_durable_receipts_have_full_document_budget(self):
        for depth in (127, 128, 129):
            body = nest(depth)
            headers = {"X-Fixture-Key": str(depth), "X-Fixture-Session": "depth"}
            for _ in range(2):
                status, data = self.post("/go", body, headers)
                if depth <= 128:
                    self.assertEqual(status, 200, data if status != 200 else "")
                    self.assertEqual(data, nest(124))
                else:
                    self.assertEqual(status, 400)
                    self.assertIn("error", data)
        # The public Python request is itself the input document.
        with self.assertRaises(Invalid):
            self.store.consume(
                "depth",
                {"method": "POST", "path": "/go", "body": nest(128)},
                "native",
                version=self.version,
            )

    def test_case_object_and_case_source_use_the_same_input_depth(self):
        for depth in (127, 128, 129):
            for field in ("case", "case_source"):
                value = case(depth)
                payload = {
                    "version": self.version,
                    field: json.dumps(value) if field.endswith("_source") else value,
                }
                status, result = self.post("/__fixtureharbor/run", payload)
                with self.subTest(depth=depth, field=field):
                    if depth == 129:
                        self.assertEqual(status, 400)
                        self.assertIn("error", result)
                    else:
                        self.assertEqual(status, 200, result.get("error"))
                        self.assertTrue(result["passed"])

    def test_single_case_report_uses_standalone_case_budget(self):
        for name in ["case", "case_source"]:
            for depth in [128, 129]:
                value = case(depth)
                status, body = self.post(
                    "/__fixtureharbor/report",
                    {
                        "version": self.version,
                        name: json.dumps(value) if name.endswith("_source") else value,
                    },
                )
                self.assertEqual(
                    status, 200 if depth == 128 else 400, body.get("error")
                )
                if depth == 128:
                    self.assertIn("FixtureHarbor / PASS", body["html"])
                else:
                    self.assertIn("error", body)

    def test_bundle_replay_preserves_max_depth_source_documents(self):
        from fixtureharbor.bundle import freeze, replay

        path = self.directory / "run.fhb"
        freeze(path, scenario(128), {}, [case(127)])
        self.assertTrue(replay(path)["passed"])
        with self.assertRaises(Invalid):
            freeze(self.directory / "bad.fhb", scenario(129), {}, [case(127)])

    def test_trace_single_case_uses_full_case_budget(self):
        for depth in [128, 129]:
            status, data = self.post(
                "/__fixtureharbor/trace",
                {
                    "versions": [self.version, self.version],
                    "case_source": json.dumps(case(depth)),
                },
            )
            self.assertEqual(status, 200 if depth == 128 else 400, data.get("error"))
            if depth == 128:
                self.assertIsNone(
                    json.loads(data["display_text"])["first_deviating_version"]
                )
