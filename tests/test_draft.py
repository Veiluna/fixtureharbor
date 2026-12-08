import json
import unittest

from fixtureharbor.core import Invalid
from fixtureharbor.draft import change_draft


class DraftTests(unittest.TestCase):
    def test_copy_preserves_nested_json_and_integer_precision(self):
        request = {"method": "POST", "path": "/orders", "body": {"exact": 9007199254740993}}
        original = {"name": "retained", "steps": [{"request": request}]}
        result = json.loads(change_draft(original, {"operation": "copy", "index": 0})["source"])
        self.assertEqual(len(result["steps"]), 2)
        original["steps"][1]["request"]["body"]["exact"] = 5
        self.assertEqual(original["steps"][0]["request"]["body"]["exact"], 9007199254740993)
        self.assertEqual(result["steps"][1]["request"]["body"]["exact"], 9007199254740993)

    def test_empty_is_unrunnable_and_invalid_index_does_not_copy(self):
        self.assertFalse(change_draft({"name": "empty", "steps": []}, {"operation": "open"})["runnable"])
        with self.assertRaises(Invalid):
            change_draft({"name": "empty", "steps": []}, {"operation": "copy", "index": 0})

    def test_explicit_environment_resolves_before_request_validation(self):
        request = {"method": "${REQUEST_METHOD}", "path": "/orders"}
        case = {"name": "template", "steps": [{"request": request}]}
        missing = change_draft(case, {"operation": "open"})
        self.assertEqual(missing["status"], "environment")
        self.assertFalse(missing["runnable"])
        ready = change_draft(case, {"operation": "open"}, {"REQUEST_METHOD": "POST"})
        self.assertTrue(ready["runnable"])
        self.assertEqual(json.loads(ready["source"])["steps"][0]["request"], request)
        incomplete = {"name": "blank", "steps": [{"request": {"method": "${REQUEST_METHOD}"}}]}
        self.assertEqual(change_draft(incomplete, {"operation": "open"})["status"], "incomplete")

    def test_save_unbound_path_and_run_after_binding(self):
        case = {"name": "synthetic", "steps": [{"request": {"method": "GET", "path": "/"}}]}
        def save(path, env):
            return change_draft(case, {"operation": "field", "index": 0,
                                "value": {"field": "path", "text": path}}, env)

        for path, env in [("/orders/${SEGMENT}", {}), ("${ROOT}/orders", {}),
                          ("/${KNOWN}/${MISSING}", {"KNOWN": "orders"})]:
            with self.subTest(path=path):
                saved = save(path, env)
                self.assertEqual("environment", saved["status"])
                self.assertEqual(path, json.loads(saved["source"])["steps"][0]["request"]["path"])
                active = {"SEGMENT": "demo", "ROOT": "/api", "KNOWN": "orders", "MISSING": "demo"}
                self.assertTrue(change_draft(case, {"operation": "open"}, active)["runnable"])

        for path, env in [("bad/${MISSING}", {}), ("/${MISSING}?x", {}),
                          ("/${MISSING}/${BOUND}", {"BOUND": 123}),
                          ("/${BOUND}/${MISSING}", {"BOUND": "#bad"}),
                          ("${BOUND}", {"BOUND": "relative"})]:
            with self.subTest(path=path), self.assertRaises(Invalid):
                save(path, env)

    def test_partial_path_checks_known_fragments_in_expansion_order(self):
        def save(path, values):
            case = {"name": "partial", "steps": [{"request": {"method": "POST", "path": "/orders"}}]}
            return change_draft(case, {"operation": "field", "index": 0,
                                "value": {"field": "path", "text": path}}, values)

        valid = [
            ("${PREFIX}${ORDER_PATH}", {"PREFIX": ""}, {"ORDER_PATH": "/orders"}),
            ("${A}${B}${C}", {"A": "", "B": ""}, {"C": "/orders"}),
            ("${A}orders${A}", {}, {"A": "/"}),
            ("${UNKNOWN}${TAIL}", {"TAIL": "orders"}, {"UNKNOWN": "/"}),
            ("${ROOT}${MISSING}", {"ROOT": "/"}, {"MISSING": "orders"}),
            ("${PATH}", {}, {"PATH": "/orders"}),
        ]
        for template, values, additions in valid:
            with self.subTest(template=template, values=values):
                saved = save(template, values)
                self.assertEqual("environment", saved["status"])
                self.assertEqual(template, json.loads(saved["source"])["steps"][0]["request"]["path"])
                self.assertTrue(save(template, values | additions)["runnable"])

        invalid = [
            ("${A}relative${B}", {"A": ""}),
            ("${A}${B}", {"A": "relative"}),
            ("${A}?fixed", {}), ("${A}/#fragment", {}),
            ("${A}${B}", {"B": "?bad"}), ("${A}${B}", {"B": []}),
            ("${A}", {"A": None}), ("${A}", {"A": ""}),
        ]
        for template, values in invalid:
            with self.subTest(template=template, values=values), self.assertRaises(Invalid):
                save(template, values)
