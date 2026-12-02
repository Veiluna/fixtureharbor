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


def html_report(result):
    import html

    escape = lambda v: html.escape(evidence_json(v), quote=True)
    blocks = []
    for case in result["cases"]:
        rows = []
        for step in case["steps"]:
            rows.append(
                "<article><h3>Step "
                + str(step["index"])
                + " / "
                + ("PASS" if step["passed"] else "FAIL")
                + '</h3><div class="columns"><section><b>Expected</b><pre>'
                + escape(step["expected"])
                + "</pre></section><section><b>Actual</b><pre>"
                + escape(step["actual"])
                + "</pre></section></div><pre>"
                + escape(step["failures"])
                + "</pre></article>"
            )
        blocks.append(
            "<section><h2>"
            + html.escape(case["name"])
            + "</h2>"
            + "".join(rows)
            + "</section>"
        )
    return (
        (
            '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>FixtureHarbor report</title><style>body{font:15px/1.6 system-ui;margin:40px auto;max-width:1100px;padding:20px;background:#f5f6f0;color:#183c39}article{background:white;border:1px solid #d8e2db;padding:20px;margin:15px 0;border-radius:8px}.columns{display:grid;grid-template-columns:1fr 1fr;gap:20px}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:12px/1.6 monospace}</style><h1>FixtureHarbor / '
            + ("PASS" if result["passed"] else "FAIL")
            + "</h1>"
            + "".join(blocks)
            + "<h2>Coverage</h2><pre>"
            + escape(result.get("coverage", {}))
            + "</pre></html>"
        )
        .encode("utf-8", errors="backslashreplace")
        .decode("utf-8")
    )
