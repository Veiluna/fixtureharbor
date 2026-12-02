"""Portable CI output with structured failure evidence."""

import xml.etree.ElementTree as ET
import json


def evidence_json(value):
    """Display already assembled evidence, including ill-formed Unicode."""
    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    )


def xml_text(value):
    """Represent XML 1.0-forbidden code points as visible JSON-style escapes."""

    def allowed(code):
        return (
            code in (9, 10, 13)
            or 0x20 <= code <= 0xD7FF
            or 0xE000 <= code <= 0xFFFD
            or 0x10000 <= code <= 0x10FFFF
        )

    return "".join(
        c if allowed(ord(c)) else "\\u" + format(ord(c), "04x") for c in str(value)
    )


def junit(result):
    cases = result["cases"]
    suite = ET.Element(
        "testsuite",
        name="FixtureHarbor",
        tests=str(len(cases)),
        failures=str(sum(not c["passed"] for c in cases)),
        errors="0",
    )
    for case in cases:
        node = ET.SubElement(
            suite,
            "testcase",
            name="".join(
                c if ord(c) >= 32 or c in "\t\n\r" else "\\u" + format(ord(c), "04x")
                for c in case["name"]
            ),
            classname="fixtureharbor",
        )
        failures = [s for s in case["steps"] if not s["passed"]]
        if failures:
            ET.SubElement(
                node,
                "failure",
                message="synthetic contract assertion failed",
                type="AssertionError",
            ).text = evidence_json(failures)
    for element in suite.iter():
        element.attrib = {key: xml_text(value) for key, value in element.attrib.items()}
        if element.text is not None:
            element.text = xml_text(element.text)
        if element.tail is not None:
            element.tail = xml_text(element.tail)
    return ET.tostring(suite, encoding="unicode", xml_declaration=True)
