import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from fixtureharbor.cli import main
from fixtureharbor.plan import digest


class DemoNativeFile(unittest.TestCase):
    def test_saved_preview_and_receipt_are_readable(self):
        with (
            tempfile.TemporaryDirectory() as folder,
            contextlib.redirect_stdout(io.StringIO()),
        ):
            native = Path(folder) / "native.json"
            receipt = Path(folder) / "receipt.json"
            arguments = ["plan-demo", "-o", str(native)]
            arguments.extend(["--receipt", str(receipt)])
            self.assertEqual(main(arguments), 0)
            payload = json.loads(native.read_text(encoding="utf-8"))
            self.assertTrue(payload["plan_preview"]["valid"])
            checksum = payload.pop("integrity_sha256")
            self.assertEqual(checksum, digest(payload))
            self.assertEqual(main(["receipt-diff", str(native), str(receipt)]), 0)
