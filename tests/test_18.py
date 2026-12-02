from tests.common import *
from fixtureharbor.reporting import html_report
from fixtureharbor.runner import run_suite


class OfflineReport(unittest.TestCase):
    def test_escape(self):
        c = {
            "name": "<script>alert(1)</script>",
            "steps": [
                {
                    "request": {"method": "POST", "path": "/orders"},
                    "expect": {"body": "</pre><img src=x onerror=alert(1)>"},
                }
            ],
        }
        h = html_report(run_suite(sample(), [c]))
        self.assertNotIn("<script>", h)
        self.assertNotIn("<img", h)
        self.assertIn("&lt;script&gt;", h)
        self.assertIn("Expected", h)
        self.assertNotIn("https://", h)
