"""Minimal stdio Language Server Protocol adapter for decision-context hover.

The server exposes read-only textDocument/hover over the repository-relative
file/line mappings stored by Storage. It is transport-compatible with editors
that support LSP, but is not an editor-specific extension.
"""
from __future__ import annotations

import html
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, BinaryIO
from urllib.parse import unquote, urlparse
from urllib.request import url2pathname

from . import __version__
from .domain import ValidationError
from .storage import Storage

_MAX_MESSAGE_BYTES = 4 * 1024 * 1024


class LspProtocolError(Exception):
    def __init__(self, code: int, message: str) -> None:
        super().__init__(message)
        self.code = code


class DecisionContextLsp:
    def __init__(self, storage: Storage, repo_root: str | Path) -> None:
        self.storage = storage
        self.repo_root = Path(repo_root).expanduser().resolve()
        self.shutdown_requested = False
        self.exit_requested = False

    def _relative_path(self, uri: str) -> str:
        parsed = urlparse(uri)
        if parsed.scheme != "file":
            raise ValidationError("only file:// document URIs are supported")
        path_text = url2pathname(unquote(parsed.path))
        if parsed.netloc and parsed.netloc not in ("", "localhost"):
            path_text = f"//{parsed.netloc}{path_text}"
        target = Path(path_text).resolve()
        try:
            relative = target.relative_to(self.repo_root)
        except ValueError as exc:
            raise ValidationError("document URI is outside the configured repository root") from exc
        if not relative.parts or any(part in ("", ".", "..") for part in relative.parts):
            raise ValidationError("document URI must resolve to a repository file")
        return relative.as_posix()

    @staticmethod
    def _render_snapshot(context: dict[str, Any]) -> str:
        snapshot = context["snapshot"]
        created = datetime.fromtimestamp(
            snapshot.timestamp_created / 1_000_000, tz=timezone.utc
        ).isoformat()
        emotions = ", ".join(sorted(snapshot.emotional_markers)) or "none"
        status = snapshot.metadata.get("lifecycle_status", "active")
        branches = "\n".join(
            f"- {html.escape(branch.content)} — {html.escape(branch.rejection_reason)}"
            for branch in snapshot.branches
        ) or "- none"
        return (
            f"### Decision context\n"
            f"**Project:** {html.escape(snapshot.project_context)}  \n"
            f"**Author:** {html.escape(snapshot.author)}  \n"
            f"**Created:** {html.escape(created)}  \n"
            f"**Status:** {html.escape(status)}  \n"
            f"**Markers:** {html.escape(emotions)}  \n"
            f"**Snapshot:** `{html.escape(snapshot.snapshot_id)}`\n\n"
            f"<pre>{html.escape(snapshot.content)}</pre>\n\n"
            f"**Rejected alternatives**\n{branches}"
        )

    def hover(self, params: dict[str, Any]) -> dict[str, Any] | None:
        try:
            document = params["textDocument"]
            position = params["position"]
            uri = document["uri"]
            line = position["line"]
        except (KeyError, TypeError) as exc:
            raise LspProtocolError(-32602, "textDocument/hover requires URI and line position") from exc
        if not isinstance(uri, str) or not isinstance(line, int) or isinstance(line, bool) or line < 0:
            raise LspProtocolError(-32602, "invalid document URI or zero-based line")
        try:
            relative_path = self._relative_path(uri)
            contexts = self.storage.contexts_for_line(relative_path, line + 1)
        except ValidationError as exc:
            raise LspProtocolError(-32602, str(exc)) from exc
        if not contexts:
            return None
        markdown = "\n\n---\n\n".join(
            self._render_snapshot(item) for item in contexts
        )
        return {"contents": {"kind": "markdown", "value": markdown}}

    def handle(self, message: dict[str, Any]) -> dict[str, Any] | None:
        if not isinstance(message, dict) or message.get("jsonrpc") != "2.0":
            raise LspProtocolError(-32600, "invalid JSON-RPC 2.0 message")
        method = message.get("method")
        if not isinstance(method, str):
            raise LspProtocolError(-32600, "JSON-RPC method is required")
        request_id = message.get("id")
        params = message.get("params") or {}
        if method == "initialize":
            result = {
                "capabilities": {
                    "textDocumentSync": {"openClose": False, "change": 0},
                    "hoverProvider": True,
                },
                "serverInfo": {"name": "Ynifed Decision Context", "version": __version__},
            }
        elif method == "initialized":
            return None
        elif method == "shutdown":
            self.shutdown_requested = True
            result = None
        elif method == "exit":
            self.exit_requested = True
            return None
        elif method == "textDocument/hover":
            result = self.hover(params)
        else:
            if request_id is None:
                return None
            raise LspProtocolError(-32601, f"method not found: {method}")
        if request_id is None:
            return None
        return {"jsonrpc": "2.0", "id": request_id, "result": result}

    @staticmethod
    def _read_message(stream: BinaryIO) -> dict[str, Any] | None:
        content_length: int | None = None
        while True:
            header = stream.readline()
            if not header:
                return None
            if header in (b"\r\n", b"\n"):
                break
            try:
                name, value = header.decode("ascii").split(":", 1)
            except (UnicodeDecodeError, ValueError) as exc:
                raise LspProtocolError(-32600, "malformed LSP header") from exc
            if name.strip().lower() == "content-length":
                try:
                    content_length = int(value.strip())
                except ValueError as exc:
                    raise LspProtocolError(-32600, "invalid Content-Length header") from exc
        if content_length is None or content_length < 0 or content_length > _MAX_MESSAGE_BYTES:
            raise LspProtocolError(-32600, "missing or out-of-range Content-Length header")
        payload = stream.read(content_length)
        if len(payload) != content_length:
            raise LspProtocolError(-32700, "truncated JSON-RPC message body")
        try:
            message = json.loads(payload.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise LspProtocolError(-32700, "invalid UTF-8 JSON-RPC body") from exc
        if not isinstance(message, dict):
            raise LspProtocolError(-32600, "JSON-RPC body must be an object")
        return message

    @staticmethod
    def _write_message(stream: BinaryIO, message: dict[str, Any]) -> None:
        payload = json.dumps(message, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        stream.write(f"Content-Length: {len(payload)}\r\n\r\n".encode("ascii"))
        stream.write(payload)
        stream.flush()

    def serve(self, input_stream: BinaryIO | None = None,
              output_stream: BinaryIO | None = None) -> int:
        source = input_stream or sys.stdin.buffer
        sink = output_stream or sys.stdout.buffer
        while not self.exit_requested:
            try:
                message = self._read_message(source)
            except LspProtocolError as exc:
                self._write_message(sink, {
                    "jsonrpc": "2.0", "id": None,
                    "error": {"code": exc.code, "message": str(exc)},
                })
                continue
            if message is None:
                break
            request_id = message.get("id")
            try:
                response = self.handle(message)
            except LspProtocolError as exc:
                response = {
                    "jsonrpc": "2.0", "id": request_id,
                    "error": {"code": exc.code, "message": str(exc)},
                }
            except Exception:
                response = {
                    "jsonrpc": "2.0", "id": request_id,
                    "error": {"code": -32603, "message": "internal server error"},
                }
            if response is not None:
                self._write_message(sink, response)
        return 0


def serve_lsp(storage: Storage, repo_root: str | Path,
              input_stream: BinaryIO | None = None,
              output_stream: BinaryIO | None = None) -> int:
    return DecisionContextLsp(storage, repo_root).serve(input_stream, output_stream)
