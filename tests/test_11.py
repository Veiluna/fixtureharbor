from tests.common import *
from fixtureharbor.server import create_server
from fixtureharbor.store import Store
import threading, http.client


class Workbench(unittest.TestCase):
    def test_browser_api(self):
        with tempfile.TemporaryDirectory() as d:
            db = Path(d) / "s.db"
            st = Store(db)
            v = st.add(sample())
            server = create_server(db, v, port=0)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                c = http.client.HTTPConnection(
                    "127.0.0.1", server.server_port, timeout=5
                )
                c.request("GET", "/__fixtureharbor/")
                r = c.getresponse()
                self.assertEqual(r.status, 200)
                self.assertIn("场景工作台".encode("utf-8"), r.read())
                c.request("POST", "/__fixtureharbor/import", body=json.dumps(sample()))
                r = c.getresponse()
                self.assertEqual(json.loads(r.read())["version"], v)
                c.request("GET", "/__fixtureharbor/versions")
                r = c.getresponse()
                self.assertEqual(len(json.loads(r.read())), 1)
                c.close()
            finally:
                server.shutdown()
                server.server_close()
                thread.join()
