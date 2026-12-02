import unittest
from fixtureharbor.core import Invalid
from fixtureharbor.environment import resolve


class EnvironmentInput(unittest.TestCase):
    def test_original_document_validated_before_substitution(self):
        for document in [{"\ud800": 1}, {"items": ["\udfff"]}, [float("inf")]]:
            with self.subTest(document=document), self.assertRaises(Invalid):
                resolve(document, {})
        self.assertEqual(
            resolve({"港": ["海${wave}"]}, {"wave": "🌊"}), {"港": ["海🌊"]}
        )

    def test_row_cannot_hide_invalid_base_environment(self):
        from fixtureharbor.runner import run_suite

        request = {"method": "POST", "path": "/orders"}
        scenario = {
            "name": "海",
            "rules": [
                {"id": "ok", "when": request, "response": {"status": 200, "body": "港"}}
            ],
        }
        table = {
            "name": "ordered",
            "steps": [{"request": request, "expect": {"body": "港"}}],
            "rows": [{"city": "港"}],
        }
        for value in ["\ud800", {"nested": ["\udfff"]}, float("nan")]:
            with self.subTest(value=value), self.assertRaises(Invalid):
                run_suite(scenario, [table], {"city": value})
        self.assertTrue(run_suite(scenario, [table], {"city": "🌊"})["passed"])
        with self.assertRaises(Invalid):
            run_suite(scenario, [dict(table, rows=[{1: "value"}])], {})

    def test_malformed_tables_raise_invalid_before_expansion(self):
        from fixtureharbor.runner import run_suite

        request = {"method": "POST", "path": "/orders"}
        scenario = {
            "name": "港",
            "rules": [{"id": "ok", "when": request, "response": {"status": 200}}],
        }
        steps = [{"request": request}]
        for case in [
            {"name": ["\udfff"], "steps": steps},
            {"steps": [{"request": {"method": "POST", "path": "/\ud800"}}]},
            {"name": 123, "steps": steps},
            {"name": "", "steps": steps},
            {"steps": steps},
            {"name": "missing steps"},
            {"name": "empty", "steps": []},
            {"name": "${name}", "steps": steps},
        ]:
            with self.subTest(case=case), self.assertRaises(Invalid):
                run_suite(scenario, [dict(case, rows=[{"name": 123}])])
