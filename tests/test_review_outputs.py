from tests.common import *
import os
from unittest.mock import patch


class SafeOutputReview(unittest.TestCase):
    def test_existing_and_duplicate_destinations_preserve_inputs(self):
        from fixtureharbor.outputs import write_new_artifacts

        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            source = p / "input.json"
            source.write_bytes(b"original")
            target = p / "report.xml"
            with self.assertRaises(Invalid):
                write_new_artifacts([(target, b"xml"), (source, b"html")], [source])
            self.assertFalse(target.exists())
            self.assertEqual(source.read_bytes(), b"original")
            with self.assertRaises(Invalid):
                write_new_artifacts(
                    [(target, b"xml"), (p / "." / "report.xml", b"html")]
                )
            self.assertFalse(target.exists())

    def test_hardlink_and_symlink_targets(self):
        from fixtureharbor.outputs import write_new_artifacts

        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            source = p / "db.sqlite3"
            source.write_bytes(b"database")
            alias = p / "alias"
            os.link(source, alias)
            with self.assertRaises(Invalid):
                write_new_artifacts([(alias, b"replaced")])
            self.assertEqual(source.read_bytes(), b"database")
            # Symbolic-link creation may require Windows developer privileges.
            link = p / "symbolic"
            try:
                link.symlink_to(source)
            except OSError:
                pass
            else:
                with self.assertRaises(Invalid):
                    write_new_artifacts([(link, b"replaced")])
                self.assertEqual(source.read_bytes(), b"database")

    def test_group_rollback_and_exclusive_race(self):
        from fixtureharbor.outputs import write_new_artifacts

        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            first = p / "first"
            second = p / "second"
            real = os.link

            def failing(source, target):
                if Path(target) == second:
                    raise OSError("simulated second publication failure")
                return real(source, target)

            with patch("fixtureharbor.outputs.os.link", side_effect=failing):
                with self.assertRaises(OSError):
                    write_new_artifacts([(first, b"one"), (second, b"two")])
            self.assertFalse(first.exists())
            self.assertFalse(second.exists())
            self.assertEqual(list(p.iterdir()), [])

    def test_cli_input_collision_is_non_destructive(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            s = p / "s"
            c = p / "c"
            s.write_text(json.dumps(sample()))
            c.write_text(
                '[{"name":"case","steps":[{"request":{"method":"POST","path":"/orders"}}]}]'
            )
            original = s.read_bytes()
            r = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "fixtureharbor",
                    "run",
                    str(s),
                    str(c),
                    "--junit",
                    str(s),
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertEqual(s.read_bytes(), original)
