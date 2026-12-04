from __future__ import annotations

import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from ynifed.cli import main


class CliTests(unittest.TestCase):
    def test_end_to_end_commands(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            db = str(Path(directory) / "cli.db")
            output = io.StringIO()
            with redirect_stdout(output):
                self.assertEqual(main([
                    "capture", "first idea", "--project", "demo",
                    "--emotion", "focus", "--db", db
                ]), 0)
            snapshot_id = next(
                line.split(": ", 1)[1] for line in output.getvalue().splitlines()
                if line.startswith("Snapshot created:")
            )

            output = io.StringIO()
            with redirect_stdout(output):
                self.assertEqual(main([
                    "branch", "--id", snapshot_id, "--content", "old route",
                    "--reason", "too costly", "--db", db
                ]), 0)
            self.assertIn("Branch added:", output.getvalue())

            output = io.StringIO()
            with redirect_stdout(output):
                self.assertEqual(main([
                    "capture", "second idea", "--project", "demo", "--db", db
                ]), 0)
            second_id = next(
                line.split(": ", 1)[1] for line in output.getvalue().splitlines()
                if line.startswith("Snapshot created:")
            )

            output = io.StringIO()
            with redirect_stdout(output):
                self.assertEqual(main([
                    "relate", second_id, snapshot_id, "extends",
                    "--note", "evolved from first", "--db", db
                ]), 0)
            self.assertIn("Relation added:", output.getvalue())

            output = io.StringIO()
            with redirect_stdout(output):
                self.assertEqual(main([
                    "evolve", snapshot_id, "improved idea", "--emotion", "confidence",
                    "--expected-version", "1", "--db", db
                ]), 0)
            self.assertIn("(version 2)", output.getvalue())

            output = io.StringIO()
            with redirect_stdout(output):
                self.assertEqual(main(["show", snapshot_id, "--db", db]), 0)
            self.assertIn('"revisions"', output.getvalue())
            self.assertIn("first idea", output.getvalue())

            output = io.StringIO()
            with redirect_stdout(output):
                self.assertEqual(main([
                    "timeline", "--project", "demo", "--format", "list", "--db", db
                ]), 0)
            self.assertIn("improved idea", output.getvalue())

            output = io.StringIO()
            with redirect_stdout(output):
                self.assertEqual(main(["export", "--format", "json", "--db", db]), 0)
            self.assertIn('"schema": "ynifed.graph/v1"', output.getvalue())

    def test_invalid_emotion_returns_error(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            stderr = io.StringIO()
            with redirect_stderr(stderr):
                status = main([
                    "capture", "idea", "--emotion", "unknown",
                    "--db", str(Path(directory) / "x.db")
                ])
            self.assertEqual(status, 2)
            self.assertIn("invalid emotion", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
