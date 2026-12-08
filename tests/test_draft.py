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
