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

    def test_decision_context_extension_commands(self) -> None:
        from ynifed.archive import read_evs

        with tempfile.TemporaryDirectory() as directory:
            db = str(Path(directory) / "extensions.db")
            output = io.StringIO()
            with redirect_stdout(output):
                self.assertEqual(main([
                    "capture", "bounded allocator decision", "--project", "extensions",
                    "--emotion", "uncertainty", "--db", db
                ]), 0)
            snapshot_id = next(
                line.split(": ", 1)[1] for line in output.getvalue().splitlines()
                if line.startswith("Snapshot created:")
            )

            with redirect_stdout(io.StringIO()):
                self.assertEqual(main([
                    "status", snapshot_id, "abandoned", "--reason", "replaced after review",
                    "--db", db
                ]), 0)
                self.assertEqual(main([
                    "context-bind", snapshot_id, "src/allocator.rpr", "4", "16", "--db", db
                ]), 0)
            output = io.StringIO()
            with redirect_stdout(output):
                self.assertEqual(main([
                    "context-at", "src/allocator.rpr", "8", "--db", db
                ]), 0)
            self.assertIn(snapshot_id, output.getvalue())

            output = io.StringIO()
            with redirect_stdout(output):
                self.assertEqual(main(["signals", "--project", "extensions", "--db", db]), 0)
            self.assertIn('"total_snapshots": 1', output.getvalue())

            output = io.StringIO()
            with redirect_stdout(output):
                self.assertEqual(main(["risk", snapshot_id, "--db", db]), 0)
            self.assertIn('"method": "deterministic-rules-v1"', output.getvalue())

            dashboard_path = Path(directory) / "signals.html"
            with redirect_stdout(io.StringIO()):
                self.assertEqual(main([
                    "signals", "--project", "extensions", "--format", "html",
                    "--output", str(dashboard_path), "--db", db
                ]), 0)
            self.assertIn("Weekly uncertainty trend", dashboard_path.read_text(encoding="utf-8"))

            second_output = io.StringIO()
            with redirect_stdout(second_output):
                self.assertEqual(main([
                    "capture", "bounded allocator implementation refinement",
                    "--project", "extensions", "--db", db
                ]), 0)
            second_id = next(
                line.split(": ", 1)[1] for line in second_output.getvalue().splitlines()
                if line.startswith("Snapshot created:")
            )
            svg_path = Path(directory) / "logic-evolution.svg"
            with redirect_stdout(io.StringIO()):
                self.assertEqual(main([
                    "logic-diff", snapshot_id, second_id, "--format", "svg",
                    "--output", str(svg_path), "--db", db
                ]), 0)
            self.assertIn("<svg", svg_path.read_text(encoding="utf-8"))

            diff_path = Path(directory) / "change.diff"
            diff_path.write_text("+ bounded allocator implementation\n", encoding="utf-8")
            output = io.StringIO()
            with redirect_stdout(output):
                self.assertEqual(main([
                    "covenant-check", snapshot_id, "--diff", str(diff_path),
                    "--linked-snapshot-id", snapshot_id, "--db", db
                ]), 0)
            self.assertIn('"mode": "advisory', output.getvalue())

            archive_path = Path(directory) / "decision.evs"
            with redirect_stdout(io.StringIO()):
                self.assertEqual(main([
                    "archive", snapshot_id, "--output", str(archive_path), "--db", db
                ]), 0)
            self.assertEqual(read_evs(archive_path).snapshot_id, snapshot_id)

            with redirect_stdout(io.StringIO()):
                self.assertEqual(main(["audit", "seal-all", "--db", db]), 0)
                self.assertEqual(main(["audit", "verify", "--db", db]), 0)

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
