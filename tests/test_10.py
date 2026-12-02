from tests.common import *
from fixtureharbor.server import create_server
from fixtureharbor.store import Store
import threading, http.client


class Network(unittest.TestCase):
    def test_real_http(self):
        with tempfile.TemporaryDirectory() as d:
            db = Path(d) / "s.db"
            st = Store(db)
            v = st.add(sample())
            with self.assertRaises(Invalid):
                create_server(db, v, "0.0.0.0", 0)
            server = create_server(db, v, port=0)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                client = http.client.HTTPConnection(
                    "127.0.0.1", server.server_port, timeout=5
                )
                client.request("POST", "/orders")
                response = client.getresponse()
                self.assertEqual(response.status, 201)
                self.assertEqual(json.loads(response.read())["id"], "order-demo")
                client.request(
                    "POST", "/orders", headers={"Origin": "http://foreign.invalid"}
                )
                response = client.getresponse()
                self.assertEqual(response.status, 400)
                response.read()
                client.close()
            finally:
                server.shutdown()
                server.server_close()
                thread.join()
