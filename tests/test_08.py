from tests.common import *
from fixtureharbor.store import Store


class Library(unittest.TestCase):
    def test_canonical_versions(self):
        with tempfile.TemporaryDirectory() as d:
            a = Store(Path(d) / "library.db")
            s = sample()
            digest = a.add(s)
            self.assertEqual(a.add(dict(reversed(list(s.items())))), digest)
            self.assertEqual(len(a.versions()), 1)
            self.assertEqual(Store(a.path).get(digest), s)
            s["rules"][0]["response"]["body"]["total"] = 43
            self.assertNotEqual(a.add(s), digest)
            with self.assertRaises(Invalid):
                a.get("no")
