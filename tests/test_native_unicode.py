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
