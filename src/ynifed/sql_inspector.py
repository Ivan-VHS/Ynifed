"""Bounded, read-only SQLite query support for the Ynifed desktop workbench."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import sqlite3
import time

MAX_SQL_BYTES = 16 * 1024
MAX_RESULT_ROWS = 250
MAX_RESULT_COLUMNS = 32
MAX_CELL_CHARS = 2048
MAX_RESULT_BYTES = 1024 * 1024
MAX_QUERY_SECONDS = 2.0
MAX_VM_STEPS = 2_000_000

_DENIED_FUNCTIONS = frozenset({
    "load_extension",
    "readfile",
    "writefile",
    "fts3_tokenizer",
    "randomblob",
    "zeroblob",
})
_ALLOWED_ACTIONS = {
    sqlite3.SQLITE_SELECT,
    sqlite3.SQLITE_READ,
    sqlite3.SQLITE_FUNCTION,
}
_recursive_action = getattr(sqlite3, "SQLITE_RECURSIVE", None)
if _recursive_action is not None:
    _ALLOWED_ACTIONS.add(_recursive_action)
_ALLOWED_ACTIONS = frozenset(_ALLOWED_ACTIONS)


class ReadOnlyQueryError(ValueError):
    """A query was rejected or exceeded the read-only execution budget."""


@dataclass(frozen=True, slots=True)
class QueryResult:
    """A bounded display projection of one successful SQL query."""

    columns: tuple[str, ...]
    rows: tuple[tuple[str, ...], ...]
    truncated: bool
    elapsed_ms: float


def _first_keyword(statement: str) -> str | None:
    """Read the first SQL keyword while skipping leading whitespace/comments."""
    index = 0
    length = len(statement)
    while index < length:
        while index < length and statement[index].isspace():
            index += 1
        if statement.startswith("--", index):
            newline = statement.find("\n", index + 2)
            if newline < 0:
                return None
            index = newline + 1
            continue
        if statement.startswith("/*", index):
            end = statement.find("*/", index + 2)
            if end < 0:
                raise ReadOnlyQueryError("unterminated leading SQL comment")
            index = end + 2
            continue
        break

    start = index
    while index < length and (statement[index].isalpha() or statement[index] == "_"):
        index += 1
    return statement[start:index].upper() or None


def _authorize(action: int, arg1: str | None, arg2: str | None,
               _database: str | None, _source: str | None) -> int:
    if action == sqlite3.SQLITE_FUNCTION:
        function_name = (arg2 or arg1 or "").lower()
        if function_name in _DENIED_FUNCTIONS:
            return sqlite3.SQLITE_DENY
    return sqlite3.SQLITE_OK if action in _ALLOWED_ACTIONS else sqlite3.SQLITE_DENY


def _apply_sqlite_limits(connection: sqlite3.Connection) -> None:
    """Apply SQLite engine limits on runtimes that expose Connection.setlimit."""
    setlimit = getattr(connection, "setlimit", None)
    if setlimit is None:
        return
    limits = (
        ("SQLITE_LIMIT_LENGTH", MAX_RESULT_BYTES),
        ("SQLITE_LIMIT_COLUMN", MAX_RESULT_COLUMNS),
        ("SQLITE_LIMIT_SQL_LENGTH", MAX_SQL_BYTES),
    )
    for constant_name, value in limits:
        category = getattr(sqlite3, constant_name, None)
        if category is not None:
            setlimit(category, value)


def _display_cell(value: object) -> str:
    if value is None:
        return "NULL"
    if isinstance(value, bytes):
        return f"<BLOB {len(value)} bytes>"
    text = str(value)
    if len(text) > MAX_CELL_CHARS:
        return text[: MAX_CELL_CHARS - 1] + "…"
    return text


def execute_read_only(database_path: str | Path, statement: str) -> QueryResult:
    """Execute one bounded SELECT/WITH statement over a read-only SQLite handle.

    No SQL statement may mutate the archive. The connection itself is opened
    with mode=ro, query_only is enabled, and SQLite's authorizer denies writes,
    schema changes, pragmas, attach/detach and extension functions.
    """
    if not isinstance(statement, str):
        raise ReadOnlyQueryError("SQL input must be text")
    if not statement.strip():
        raise ReadOnlyQueryError("enter a SELECT or WITH query")
    try:
        encoded_size = len(statement.encode("utf-8"))
    except UnicodeEncodeError as exc:
        raise ReadOnlyQueryError("SQL input must be valid UTF-8 text") from exc
    if encoded_size > MAX_SQL_BYTES:
        raise ReadOnlyQueryError(f"SQL input exceeds the {MAX_SQL_BYTES}-byte limit")
    if _first_keyword(statement) not in {"SELECT", "WITH"}:
        raise ReadOnlyQueryError("only SELECT and WITH queries are allowed")

    path = Path(database_path).expanduser()
    if not path.is_file():
        raise ReadOnlyQueryError("the local Ynifed database does not exist")
    try:
        uri = path.resolve(strict=True).as_uri() + "?mode=ro"
    except OSError as exc:
        raise ReadOnlyQueryError(f"cannot resolve the local database: {exc}") from exc

    started = time.monotonic()
    vm_steps = 0
    budget_exceeded = False

    def progress() -> int:
        nonlocal vm_steps, budget_exceeded
        vm_steps += 1000
        if vm_steps > MAX_VM_STEPS or time.monotonic() - started > MAX_QUERY_SECONDS:
            budget_exceeded = True
            return 1
        return 0

    connection: sqlite3.Connection | None = None
    try:
        connection = sqlite3.connect(uri, uri=True, timeout=1.0)
        _apply_sqlite_limits(connection)
        connection.execute("PRAGMA query_only = ON")
        connection.set_authorizer(_authorize)
        connection.set_progress_handler(progress, 1000)
        cursor = connection.execute(statement)
        if cursor.description is None:
            raise ReadOnlyQueryError("the statement did not produce a result set")
        columns = tuple(str(column[0]) for column in cursor.description)
        if len(columns) > MAX_RESULT_COLUMNS:
            raise ReadOnlyQueryError(
                f"result exceeds the {MAX_RESULT_COLUMNS}-column display limit"
            )

        rows: list[tuple[str, ...]] = []
        total_bytes = 0
        truncated = False
        while True:
            row = cursor.fetchone()
            if row is None:
                break
            if len(rows) >= MAX_RESULT_ROWS:
                truncated = True
                break
            display_row = tuple(_display_cell(value) for value in row)
            row_bytes = sum(len(value.encode("utf-8")) for value in display_row)
            if total_bytes + row_bytes > MAX_RESULT_BYTES:
                truncated = True
                break
            rows.append(display_row)
            total_bytes += row_bytes
        elapsed_ms = (time.monotonic() - started) * 1000.0
        return QueryResult(columns, tuple(rows), truncated, elapsed_ms)
    except ReadOnlyQueryError:
        raise
    except sqlite3.Error as exc:
        if budget_exceeded:
            raise ReadOnlyQueryError(
                f"query exceeded the {MAX_QUERY_SECONDS:.1f}s / {MAX_VM_STEPS:,}-step execution budget"
            ) from exc
        raise ReadOnlyQueryError(str(exc)) from exc
    finally:
        if connection is not None:
            connection.close()
