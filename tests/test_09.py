from tests.common import *
from fixtureharbor.store import Store
from concurrent.futures import ThreadPoolExecutor


class Sessions(unittest.TestCase):
    def test_restart_and_idempotency(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "s.db"
            store = Store(p)
            s = sample()
            s.update(states=["new", "done"])
            s["rules"][0].update(state="new", next="done")
            v = store.add(s)
            store.session("a", v)
            store.session("b", v)
            req = {"method": "POST", "path": "/orders"}
            with ThreadPoolExecutor(max_workers=6) as pool:
                results = list(
                    pool.map(lambda _: Store(p).consume("a", req, "one"), range(6))
                )
            self.assertTrue(all(x == results[0] for x in results))
            self.assertEqual(results[0]["state"], "done")
            self.assertFalse(Store(p).consume("a", req, "two")["matched"])
            self.assertTrue(Store(p).consume("b", req, "one")["matched"])
            with self.assertRaisesRegex(Invalid, "different request"):
                store.consume("a", {"method": "GET", "path": "/orders"}, "one")
