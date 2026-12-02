from tests.common import *
from importlib.resources import files


class StepUi(unittest.TestCase):
    def test_step_rehearsal_assets(self):
        text = files("fixtureharbor").joinpath("web", "app.js").read_text()
        self.assertIn('api("run"', text)
        self.assertIn("step.actual.state_before", text)
        self.assertIn("step.actual_text", text)
        self.assertIn(
            "Run next step",
            files("fixtureharbor").joinpath("web", "index.html").read_text(),
        )
