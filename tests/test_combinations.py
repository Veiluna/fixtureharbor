from tests.common import *
from fixtureharbor.runner import run_suite


class EmptyBatch(unittest.TestCase):
    def test_no_vacuous_green(self):
        with self.assertRaisesRegex(Invalid, "nonempty"):
            run_suite(sample(), [])
