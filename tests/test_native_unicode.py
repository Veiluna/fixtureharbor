import unittest
from tests.common import sample
from fixtureharbor.core import Engine, Invalid, canonical, validate, validate_request


class NativeUnicode(unittest.TestCase):
    def test_all_input_boundaries_reject_nested_surrogates(self):
        for body in [{"key": ["\udfff"]}, {"\ud800": 1}]:
            scenario = sample()
            scenario["rules"][0]["response"]["body"] = body
            with self.subTest(body=body), self.assertRaisesRegex(Invalid, "surrogate"):
                validate(scenario)
            with self.assertRaisesRegex(Invalid, "surrogate"):
                canonical(body)
            request = {"method": "POST", "path": "/orders" + chr(0xD800)}
            with self.assertRaisesRegex(Invalid, "surrogate"):
                validate_request(request)
            with self.assertRaisesRegex(Invalid, "surrogate"):
                Engine(sample()).step(request)
        self.assertEqual(canonical({"🌊": "海"}), '{"🌊":"海"}')

    def test_store_rejects_invalid_unicode_before_persisting(self):
        from fixtureharbor.store import Store
        import hashlib
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as directory:
            store = Store(Path(directory) / "history.db")
            scenario = sample()
            scenario["name"] = "港🌊"
            version = store.add(scenario)
            expected = hashlib.sha256(canonical(scenario).encode("utf-8")).hexdigest()
            self.assertEqual(version, expected)
            self.assertEqual(store.get(version), scenario)
            with self.assertRaisesRegex(Invalid, "surrogate"):
                store.add(dict(scenario, name="\ud800"))
            with self.assertRaisesRegex(Invalid, "surrogate"):
                store.get("\udfff")
            request = {"method": "POST", "path": "/orders"}
            for session, key, digest in [
                ("\ud800", "once", version),
                ("new", "\udfff", version),
                ("new", "once", "\ud800"),
            ]:
                with (
                    self.subTest(session=session),
                    self.assertRaisesRegex(Invalid, "surrogate"),
                ):
                    store.consume(session, request, key, version=digest)
            for session, digest in [("\ud800", version), ("new", "\udfff")]:
                with self.assertRaisesRegex(Invalid, "surrogate"):
                    store.session(session, digest)
            with self.assertRaisesRegex(Invalid, "surrogate"):
                store.consume(
                    "new", dict(request, body={"x": "\ud800"}), "once", version=version
                )
            with store.connect() as connection:
                self.assertEqual(
                    connection.execute("SELECT count(*) FROM sessions").fetchone()[0], 0
                )
                self.assertEqual(
                    connection.execute("SELECT count(*) FROM receipts").fetchone()[0], 0
                )
            self.assertTrue(
                store.consume("港", request, "意图🌊", version=version)["matched"]
            )
