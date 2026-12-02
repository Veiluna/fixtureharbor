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
