from tests.common import *
from fixtureharbor.runner import run_suite
from fixtureharbor.reporting import junit
import xml.etree.ElementTree as ET


class Xml10Review(unittest.TestCase):
    def test_every_xml_display_field_rejects_illegal_codepoints(self):
        for char in ["\x00", "\x01", "\ufffe", "\uffff", "\ud800"]:
            c = {
                "name": "name" + char,
                "steps": [
                    {
                        "request": {"method": "POST", "path": "/orders"},
                        "expect": {"body": "expected" + char},
                    }
                ],
            }
            if char == "\ud800":
                # A renderer can receive an already assembled result from another application.
                with self.assertRaisesRegex(Invalid, "surrogate"):
                    run_suite(sample(), [c])
                result = {
                    "cases": [
                        {
                            "name": c["name"],
                            "passed": False,
                            "steps": [
                                {
                                    "passed": False,
                                    "failures": [{"expected": "value" + char}],
                                }
                            ],
                        }
                    ]
                }
            else:
                result = run_suite(sample(), [c])
            text = junit(result)
            parsed = ET.fromstring(text)
            self.assertEqual(parsed.attrib["failures"], "1")
            self.assertNotIn(char, text)
