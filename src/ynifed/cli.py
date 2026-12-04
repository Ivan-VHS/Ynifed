"""Command-line interface for Ynifed."""

from __future__ import annotations

import argparse
import getpass
import json
import os
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import __version__
from .domain import YnifedError
from .storage import Storage


def _add_db_argument(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--db", default=os.environ.get("YNIFED_DB", "ynifed.db"),
                        help="SQLite database path (default: YNIFED_DB or ./ynifed.db)")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ynifed",
        description="Ynifed — chronological graph of thought snapshots.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)

    capture = commands.add_parser("capture", help="capture a new thought snapshot")
    capture.add_argument("content")
    capture.add_argument("--project", default="default")
    capture.add_argument("--author", default=getpass.getuser())
    capture.add_argument("--emotion", action="append", default=[])
    _add_db_argument(capture)

    branch = commands.add_parser("branch", help="record a rejected alternative")
    branch.add_argument("--id", dest="snapshot_id", required=True)
    branch.add_argument("--content", required=True)
    branch.add_argument("--reason", required=True)
    _add_db_argument(branch)

    relate = commands.add_parser("relate", help="connect two snapshots")
    relate.add_argument("source_id")
    relate.add_argument("target_id")
    relate.add_argument("relation_type")
    relate.add_argument("--note", default="")
    _add_db_argument(relate)

    timeline = commands.add_parser("timeline", help="show snapshots in chronological order")
    timeline.add_argument("--project")
    timeline.add_argument("--format", choices=("list", "tree", "json"), default="list")
    _add_db_argument(timeline)

    evolve = commands.add_parser("evolve", help="update snapshot content and retain a revision")
    evolve.add_argument("snapshot_id")
    evolve.add_argument("new_content")
    evolve.add_argument("--emotion")
    evolve.add_argument("--expected-version", type=int)
    _add_db_argument(evolve)

    show = commands.add_parser("show", help="show a snapshot and its revision history")
    show.add_argument("snapshot_id")
    _add_db_argument(show)

    export = commands.add_parser("export", help="export the graph as JSON or GraphML")
    export.add_argument("--format", choices=("json", "graphml"), default="json")
    export.add_argument("--project")
    export.add_argument("--output")
    _add_db_argument(export)

    backup = commands.add_parser("backup", help="create a consistent SQLite backup")
    backup.add_argument("--output", required=True)
    _add_db_argument(backup)
    return parser


def _format_time(timestamp: int) -> str:
    return datetime.fromtimestamp(timestamp / 1_000_000, tz=timezone.utc).isoformat()


def _write_atomic(path: str, payload: str) -> None:
    destination = Path(path).expanduser()
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.name + ".tmp")
    try:
        temporary.write_text(payload, encoding="utf-8", newline="\n")
        os.replace(temporary, destination)
    finally:
        if temporary.exists():
            temporary.unlink()


def _run(args: argparse.Namespace, db: Storage) -> int:
    if args.command == "capture":
        snap = db.capture_snapshot(args.content, args.author, args.project, args.emotion)
        print(f"Snapshot created: {snap.snapshot_id}")
        print(f"Project: {snap.project_context}")
        if snap.emotional_markers:
            print("Emotions: " + ", ".join(sorted(snap.emotional_markers)))
        return 0

    if args.command == "branch":
        branch = db.add_branch(args.snapshot_id, args.content, args.reason)
        print(f"Branch added: {branch.branch_id}")
        print(f"Snapshot: {args.snapshot_id}")
        print(f"Reason: {branch.rejection_reason}")
        return 0

    if args.command == "relate":
        db.add_relation(args.source_id, args.target_id, args.relation_type, args.note)
        print(f"Relation added: {args.source_id} --[{args.relation_type}]--> {args.target_id}")
        return 0

    if args.command == "timeline":
        snapshots = db.load_all_snapshots(args.project)
        if args.format == "json":
            print(db.export_json(args.project), end="")
            return 0
        if not snapshots:
            print("No snapshots found.")
            return 0
        title = f"Timeline for project: {args.project}" if args.project else "Timeline across all projects"
        print(title)
        for snap in snapshots:
            if args.format == "list":
                print(f"[{_format_time(snap.timestamp_created)}] [{snap.snapshot_id}] v{snap.version} — {snap.content}")
                if snap.emotional_markers:
                    print("    emotions: " + ", ".join(sorted(snap.emotional_markers)))
                if snap.branches:
                    print(f"    rejected branches: {len(snap.branches)}")
            else:
                print(f"* {snap.snapshot_id} ({snap.project_context}) [v{snap.version}] — {snap.content}")
                for relation in snap.relations:
                    print(f"  |-- {relation.relation_type} -> {relation.target_id} ({relation.context_note})")
                for branch in snap.branches:
                    print(f"  +-- [rejected] {branch.content} — reason: {branch.rejection_reason}")
                if snap.emotional_markers:
                    print("  |-- emotions: " + ", ".join(sorted(snap.emotional_markers)))
        return 0

    if args.command == "evolve":
        snap = db.evolve(args.snapshot_id, args.new_content, args.expected_version)
        if args.emotion:
            db.mark_emotion(args.snapshot_id, args.emotion)
            snap = db.load_snapshot(args.snapshot_id) or snap
        print(f"Snapshot evolved: {snap.snapshot_id} (version {snap.version})")
        print(f"Updated timestamp: {snap.timestamp_modified}")
        return 0

    if args.command == "show":
        snap = db.load_snapshot(args.snapshot_id)
        if snap is None:
            raise YnifedError(f"snapshot not found: {args.snapshot_id}")
        document = snap.to_dict()
        document["revisions"] = db.revision_history(args.snapshot_id)
        print(json.dumps(document, ensure_ascii=False, indent=2, sort_keys=True))
        return 0

    if args.command == "export":
        payload = db.export_json(args.project) if args.format == "json" else db.export_graphml(args.project)
        if args.output:
            _write_atomic(args.output, payload)
            print(f"Exported {len(db.load_all_snapshots(args.project))} snapshots ({args.format}) to {args.output}")
        else:
            print(payload, end="" if payload.endswith("\n") else "\n")
        return 0

    if args.command == "backup":
        target = db.backup(args.output)
        print(f"Backup created: {target}")
        return 0

    raise YnifedError(f"unsupported command: {args.command}")


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        with Storage(args.db) as db:
            return _run(args, db)
    except (YnifedError, sqlite3.Error, OSError, ValueError) as exc:
        print(f"ynifed: error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
