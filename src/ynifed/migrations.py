"""Versioned SQLite schema migrations."""
from __future__ import annotations

import sqlite3

LATEST_SCHEMA_VERSION = 2


def current_schema_version(connection: sqlite3.Connection) -> int:
    row = connection.execute("SELECT COALESCE(MAX(version), 0) FROM schema_migrations").fetchone()
    return int(row[0])


def apply_migrations(connection: sqlite3.Connection) -> int:
    """Apply ordered, idempotent migrations inside explicit transactions."""
    connection.execute(
        "CREATE TABLE IF NOT EXISTS schema_migrations (version INTEGER PRIMARY KEY, applied_at INTEGER NOT NULL)"
    )
    version = current_schema_version(connection)
    if version < 1:
        connection.execute("BEGIN IMMEDIATE")
        try:
            connection.execute(
                "INSERT INTO schema_migrations(version, applied_at) VALUES(1, ?)",
                (__import__("time").time_ns() // 1_000,),
            )
            connection.commit()
        except BaseException:
            connection.rollback()
            raise
        version = 1

    if version < 2:
        connection.execute("BEGIN IMMEDIATE")
        try:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS git_commit_bindings (
                    snapshot_id TEXT NOT NULL REFERENCES snapshots(snapshot_id) ON DELETE CASCADE,
                    repository_path TEXT NOT NULL,
                    commit_hash TEXT NOT NULL,
                    bound_at INTEGER NOT NULL,
                    PRIMARY KEY(snapshot_id, repository_path, commit_hash)
                )
            """)
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_git_bindings_commit ON git_commit_bindings(commit_hash)"
            )
            connection.execute(
                "INSERT INTO schema_migrations(version, applied_at) VALUES(2, ?)",
                (__import__("time").time_ns() // 1_000,),
            )
            connection.commit()
        except BaseException:
            connection.rollback()
            raise
        version = 2
    return version
