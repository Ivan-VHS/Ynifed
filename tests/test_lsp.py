from __future__ import annotations

import io
import json
import tempfile
import unittest
from pathlib import Path

from ynifed.lsp import DecisionContextLsp, LspProtocolError
from ynifed.storage import Storage


def frame(message: dict) -> bytes:
    payload = json.dumps(message, ensure_ascii=False).encode("utf-8")
    return f"Content-Length: {len(payload)}\r\n\r\n".encode("ascii") + payload


def read_frames(data: bytes) -> list[dict]:
    results = []
    stream = io.BytesIO(data)
    while True:
        headers = {}
        while True:
            line = stream.readline()
            if not line:
                return results
            if line in (b"\r\n", b"\n"):
                break
            name, value = line.decode("ascii").split(":", 1)
            headers[name.lower()] = value.strip()
        length = int(headers["content-length"])
        results.append(json.loads(stream.read(length).decode("utf-8")))


class LspTests(unittest.TestCase):
    def test_hover_returns_context_for_zero_based_editor_line(self) -> None:
        with tempfile.TemporaryDirectory() as directory, Storage(":memory:") as db:
            root = Path(directory)
            source = root / "src" / "allocator file.py"
            source.parent.mkdir()
            source.write_text("line one\nline two\nline three\n", encoding="utf-8")
            snap = db.capture_snapshot(
                "Use a bounded allocator <review>", "tester", "DAK",
                ["focus"], {"lifecycle_status": "accepted"},
            )
            db.bind_context(snap.snapshot_id, "src/allocator file.py", 3, 3)
            server = DecisionContextLsp(db, root)
            result = server.hover({
                "textDocument": {"uri": source.as_uri()},
                "position": {"line": 2, "character": 0},
            })
            self.assertIsNotNone(result)
            assert result is not None
            markdown = result["contents"]["value"]
            self.assertIn(snap.snapshot_id, markdown)
            self.assertIn("Use a bounded allocator &lt;review&gt;", markdown)
            self.assertIn("**Status:** accepted", markdown)
            self.assertIn("**Markers:** focus", markdown)

    def test_hover_rejects_documents_outside_workspace(self) -> None:
        with tempfile.TemporaryDirectory() as workspace, tempfile.TemporaryDirectory() as outside:
            with Storage(":memory:") as db:
                server = DecisionContextLsp(db, workspace)
                file_path = Path(outside) / "secret.py"
                file_path.write_text("not in workspace", encoding="utf-8")
                with self.assertRaises(LspProtocolError) as caught:
                    server.hover({
                        "textDocument": {"uri": file_path.as_uri()},
                        "position": {"line": 0, "character": 0},
                    })
                self.assertEqual(caught.exception.code, -32602)

    def test_initialize_and_exit_follow_stdio_framing(self) -> None:
        with tempfile.TemporaryDirectory() as directory, Storage(":memory:") as db:
            server = DecisionContextLsp(db, directory)
            incoming = (
                frame({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
                + frame({"jsonrpc": "2.0", "method": "exit"})
            )
            output = io.BytesIO()
            self.assertEqual(server.serve(io.BytesIO(incoming), output), 0)
            responses = read_frames(output.getvalue())
            self.assertEqual(len(responses), 1)
            self.assertTrue(responses[0]["result"]["capabilities"]["hoverProvider"])

    def test_non_file_document_uri_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory, Storage(":memory:") as db:
            server = DecisionContextLsp(db, directory)
            with self.assertRaises(LspProtocolError):
                server.hover({
                    "textDocument": {"uri": "https://example.com/file.py"},
                    "position": {"line": 0, "character": 0},
                })


if __name__ == "__main__":
    unittest.main()
