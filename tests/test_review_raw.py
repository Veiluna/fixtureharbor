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
