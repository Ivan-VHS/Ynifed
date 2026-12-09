from __future__ import annotations

import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from ynifed.sql_inspector import (
    MAX_RESULT_ROWS,
    ReadOnlyQueryError,
    execute_read_only,
)


class ReadOnlySqlInspectorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "archive.db"
        with closing(sqlite3.connect(self.path)) as connection:
            connection.executescript(
                """
                CREATE TABLE snapshots (
                    snapshot_id TEXT PRIMARY KEY,
                    project_context TEXT NOT NULL,
                    content TEXT NOT NULL,
                    timestamp_created INTEGER NOT NULL
                );
                INSERT INTO snapshots VALUES
                    ('one', 'Reaper', 'Initial compiler plan', 100),
                    ('two', 'VentuSample', 'Musical timeline', 200),
                    ('three', 'Reaper', 'Formatter improvements', 300);
                """
            )
            connection.commit()

    def tearDown(self) -> None:
        self.temp.cleanup()

    def test_select_returns_bounded_display_rows(self) -> None:
        result = execute_read_only(
            self.path,
            "SELECT project_context, COUNT(*) AS decisions "
            "FROM snapshots GROUP BY project_context ORDER BY project_context",
        )
        self.assertEqual(result.columns, ("project_context", "decisions"))
        self.assertEqual(
            result.rows,
            (("Reaper", "2"), ("VentuSample", "1")),
        )
        self.assertFalse(result.truncated)
        self.assertGreaterEqual(result.elapsed_ms, 0.0)

    def test_with_query_and_leading_comments_are_supported(self) -> None:
        result = execute_read_only(
            self.path,
            "-- local report\n"
            "WITH recent AS (SELECT snapshot_id FROM snapshots WHERE timestamp_created >= 200) "
            "SELECT COUNT(*) AS total FROM recent",
        )
        self.assertEqual(result.rows, (("2",),))

    def test_write_and_schema_statements_are_rejected(self) -> None:
        for statement in (
            "DELETE FROM snapshots",
            "UPDATE snapshots SET content = 'changed'",
            "CREATE TABLE injected (value TEXT)",
            "PRAGMA table_info(snapshots)",
            "ATTACH DATABASE ':memory:' AS external",
        ):
            with self.subTest(statement=statement):
                with self.assertRaises(ReadOnlyQueryError):
                    execute_read_only(self.path, statement)

        with closing(sqlite3.connect(self.path)) as connection:
            self.assertEqual(connection.execute("SELECT COUNT(*) FROM snapshots").fetchone()[0], 3)
            self.assertEqual(
                connection.execute(
                    "SELECT COUNT(*) FROM sqlite_master WHERE name = 'injected'"
                ).fetchone()[0],
                0,
            )

    def test_authorizer_denies_dangerous_optional_functions(self) -> None:
        with self.assertRaises(ReadOnlyQueryError):
            execute_read_only(self.path, "SELECT load_extension('not-a-real-extension')")
        with self.assertRaises(ReadOnlyQueryError):
            execute_read_only(self.path, "SELECT writefile('/tmp/not-written', 'x')")

    def test_multiple_statements_are_rejected(self) -> None:
        with self.assertRaises(ReadOnlyQueryError):
            execute_read_only(
                self.path,
                "SELECT * FROM snapshots; DELETE FROM snapshots",
            )

    def test_result_row_limit_is_reported(self) -> None:
        result = execute_read_only(
            self.path,
            "WITH RECURSIVE numbers(value) AS ("
            "SELECT 1 UNION ALL SELECT value + 1 FROM numbers WHERE value <= 300"
            ") SELECT value FROM numbers",
        )
        self.assertEqual(len(result.rows), MAX_RESULT_ROWS)
        self.assertTrue(result.truncated)

    def test_rejects_oversized_input_and_missing_database(self) -> None:
        with self.assertRaises(ReadOnlyQueryError):
            execute_read_only(self.path, "SELECT 1 -- " + ("x" * 20_000))
        with self.assertRaises(ReadOnlyQueryError):
            execute_read_only(self.path.parent / "missing.db", "SELECT 1")

    def test_open_mode_is_read_only(self) -> None:
        execute_read_only(self.path, "SELECT COUNT(*) FROM snapshots")
        with closing(
            sqlite3.connect(f"file:{self.path.as_posix()}?mode=ro", uri=True)
        ) as connection:
            with self.assertRaises(sqlite3.OperationalError):
                connection.execute("DELETE FROM snapshots")


if __name__ == "__main__":
    unittest.main()
