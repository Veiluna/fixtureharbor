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
