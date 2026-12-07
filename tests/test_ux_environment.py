import json
import threading
import unittest
import tempfile
import urllib.request
from pathlib import Path
from fixtureharbor.server import create_server
from fixtureharbor.store import Store


class EnvironmentPreview(unittest.TestCase):
    def test_explicit_environment_validation_is_read_only(self):
        with tempfile.TemporaryDirectory() as folder:
            db = str(Path(folder) / 'test.sqlite')
            store = Store(db)
            version = store.add({"name": "synthetic", "rules": [{"id": "demo", "when": {"method": "GET", "path": "/demo"}, "response": {"status": 200}}]})
            server = create_server(db, version, port=0)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                url = f'http://127.0.0.1:{server.server_port}/__fixtureharbor/environment-preview'
                request = urllib.request.Request(url, json.dumps({"environment_source": '{"synthetic_name":"demo"}'}).encode(), {'Content-Type': 'application/json'})
                with urllib.request.urlopen(request) as response:
                    self.assertEqual(json.load(response), {"keys": ["synthetic_name"]})
                self.assertEqual(len(store.versions()), 1)
            finally:
                server.shutdown()
                server.server_close()
