"""Minimal, read-only Language Server Protocol hover provider."""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from typing import BinaryIO
from urllib.parse import unquote, urlparse

from .storage import Storage


def _normal_path(value: str) -> str:
    return os.path.normcase(os.path.abspath(os.path.expanduser(value)))


def _uri_to_path(uri: str) -> str:
    parsed = urlparse(uri)
    if parsed.scheme != "file":
        return uri
    path = unquote(parsed.path)
    if os.name == "nt" and path.startswith("/") and len(path) > 2 and path[2] == ":":
        path = path[1:]
    return path


def find_snapshot_for_location(storage: Storage, file_path: str, line: int):
    """Return the newest snapshot mapped to a 1-based file line, or None."""
    target = _normal_path(file_path)
    matches = []
    for snapshot in storage.load_all_snapshots():
        mapped = snapshot.metadata.get("code_file")
        if not mapped or _normal_path(mapped) != target:
            continue
        try:
            start = int(snapshot.metadata.get("code_line_start", "1"))
            end = int(snapshot.metadata.get("code_line_end", str(start)))
        except ValueError:
            continue
        if start <= line <= end:
            matches.append(snapshot)
    return max(
        matches,
        key=lambda item: (item.timestamp_created, item.snapshot_id),
        default=None,
    )


def handle_hover_request(storage: Storage, params: dict[str, object]) -> dict[str, object] | None:
    document = params.get("textDocument", {})
    position = params.get("position", {})
    if not isinstance(document, dict) or not isinstance(position, dict):
        return None
    uri = document.get("uri")
    line = position.get("line")
    if not isinstance(uri, str) or not isinstance(line, int) or line < 0:
        return None
    snapshot = find_snapshot_for_location(storage, _uri_to_path(uri), line + 1)
    if snapshot is None:
        return None
    created = datetime.fromtimestamp(
        snapshot.timestamp_created / 1_000_000, tz=timezone.utc
    ).isoformat()
    emotions = ", ".join(sorted(snapshot.emotional_markers)) or "none"
    markdown = (
        "**Idea:** {}\n\n**Author:** {}\n\n**Created:** {}\n\n"
        "**Version:** {}\n\n**Emotions:** {}\n\n**Snapshot:** {}"
    ).format(
        snapshot.content, snapshot.author, created,
        snapshot.version, emotions, snapshot.snapshot_id
    )
    return {"contents": {"kind": "markdown", "value": markdown}}


def serve_lsp(
    storage: Storage,
    input_stream: BinaryIO | None = None,
    output_stream: BinaryIO | None = None,
) -> None:
    """Serve initialize, hover, shutdown and exit over Content-Length framed stdio."""
    source = input_stream or sys.stdin.buffer
    sink = output_stream or sys.stdout.buffer

    def send(message: dict[str, object]) -> None:
        payload = json.dumps(
            message, ensure_ascii=False, separators=(",", ":")
        ).encode("utf-8")
        sink.write(("Content-Length: {}\r\n\r\n".format(len(payload))).encode("ascii"))
        sink.write(payload)
        sink.flush()

    while True:
        headers: dict[str, str] = {}
        while True:
            line = source.readline()
            if not line:
                return
            if line in (b"\r\n", b"\n"):
                break
            name, separator, value = line.decode("ascii", errors="replace").partition(":")
            if separator:
                headers[name.strip().lower()] = value.strip()
        try:
            length = int(headers.get("content-length", "0"))
        except ValueError:
            return
        if length <= 0:
            return
        body = source.read(length)
        if len(body) != length:
            return
        try:
            request = json.loads(body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return
        if not isinstance(request, dict):
            continue
        method = request.get("method")
        request_id = request.get("id")
        params = request.get("params", {})
        if method == "exit":
            return
        if method in ("initialized", "$/cancelRequest"):
            continue
        if method == "initialize":
            send({
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "capabilities": {
                        "hoverProvider": True,
                        "textDocumentSync": 0,
                    }
                },
            })
        elif method == "shutdown":
            send({"jsonrpc": "2.0", "id": request_id, "result": None})
        elif method == "textDocument/hover":
            hover = handle_hover_request(storage, params) if isinstance(params, dict) else None
            send({"jsonrpc": "2.0", "id": request_id, "result": hover})
        elif request_id is not None:
            send({
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {"code": -32601, "message": "Method not found"},
            })
