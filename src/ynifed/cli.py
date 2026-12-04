"""Command-line interface for Ynifed."""
from __future__ import annotations

import argparse
import getpass
import json
import os
import sqlite3
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import __version__
from .analytics import calculate_health
from .backends import JsonGraphBackend
from .audit import AuditTrail
from .covenant import verify_pact_implementation
from .domain import NotFoundError, ValidationError, YnifedError, validate_emotion
from .exporters import render_graph_svg, render_timeline_html
from .git_integration import bind_to_commit, get_project_commits
from .lsp import serve_lsp
from .maintenance import find_ghosts
from .risk import assess_risk
from .storage import Storage
from .temporal_diff import analyze_logic_evolution, render_evolution_svg
from .visualization import render_html, render_svg


def _add_db_argument(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--db", default=os.environ.get("YNIFED_DB", "ynifed.db"),
        help="SQLite database path (default: YNIFED_DB or ./ynifed.db)"
    )


def _parse_key_values(values: list[str], option: str) -> dict[str, str]:
    result: dict[str, str] = {}
    for value in values:
        key, separator, content = value.partition("=")
        if not separator or not key.strip():
            raise ValidationError("{} expects KEY=VALUE entries".format(option))
        if key in result:
            raise ValidationError("{} contains duplicate key {!r}".format(option, key))
        result[key] = content
    return result


def _audit_key() -> bytes:
    value = os.environ.get("YNIFED_AUDIT_KEY")
    if value is None or len(value.encode("utf-8")) < 16:
        raise ValidationError("YNIFED_AUDIT_KEY must be set and contain at least 16 UTF-8 bytes")
    return value.encode("utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ynifed",
        description="Ynifed — chronological graph of thought snapshots.",
    )
    parser.add_argument("--version", action="version", version="%(prog)s {}".format(__version__))
    commands = parser.add_subparsers(dest="command", required=True)

    capture = commands.add_parser("capture", help="capture a new thought snapshot")
    capture.add_argument("content")
    capture.add_argument("--project", default="default")
    capture.add_argument("--author", default=getpass.getuser())
    capture.add_argument("--emotion", action="append", default=[])
    capture.add_argument("--metadata", action="append", default=[], metavar="KEY=VALUE")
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

    export = commands.add_parser("export", help="export the graph as JSON, GraphML, HTML or SVG")
    export.add_argument("--format", choices=("json", "graphml", "html", "svg"), default="json")
    export.add_argument("--project")
    export.add_argument("--output")
    _add_db_argument(export)

    backup = commands.add_parser("backup", help="create a consistent SQLite backup")
    backup.add_argument("--output", required=True)
    _add_db_argument(backup)

    health = commands.add_parser("health", help="aggregate project-level emotion markers")
    health.add_argument("--project")
    _add_db_argument(health)

    risk = commands.add_parser("risk", help="calculate a heuristic risk score for a snapshot")
    risk.add_argument("snapshot_id")
    _add_db_argument(risk)

    ghosts = commands.add_parser("ghosts", help="list stale local Git branches without deleting them")
    ghosts.add_argument("--repo", default=".")
    ghosts.add_argument("--inactive-days", type=int, default=90)
    ghosts.add_argument("--include-remote", action="store_true")
    _add_db_argument(ghosts)

    status = commands.add_parser("status", help="set a snapshot lifecycle status")
    status.add_argument("snapshot_id")
    status.add_argument("value", choices=("active", "accepted", "abandoned", "superseded"))
    _add_db_argument(status)

    git_bind = commands.add_parser("git-bind", help="bind a snapshot to a Git commit")
    git_bind.add_argument("snapshot_id")
    git_bind.add_argument("--repo", default=".")
    git_bind.add_argument("--commit", default="HEAD")
    _add_db_argument(git_bind)

    git_log = commands.add_parser("git-log", help="list recent commits in a repository")
    git_log.add_argument("--repo", default=".")
    git_log.add_argument("--limit", type=int, default=100)
    _add_db_argument(git_log)

    diff = commands.add_parser("diff", help="compare the evolution of two snapshots")
    diff.add_argument("old_snapshot_id")
    diff.add_argument("new_snapshot_id")
    diff.add_argument("--svg")
    _add_db_argument(diff)

    pact = commands.add_parser("pact-check", help="check explicit snapshot requirements against a diff")
    pact.add_argument("snapshot_id")
    pact.add_argument("--diff", required=True, dest="diff_path")
    pact.add_argument("--deviation", action="append", default=[], metavar="CONCEPT=REASON")
    _add_db_argument(pact)

    audit_sign = commands.add_parser("audit-sign", help="append an HMAC-signed snapshot audit entry")
    audit_sign.add_argument("snapshot_id")
    audit_sign.add_argument("--signer", default=getpass.getuser())
    _add_db_argument(audit_sign)

    audit_verify = commands.add_parser("audit-verify", help="verify the HMAC audit hash chain")
    _add_db_argument(audit_verify)

    lsp = commands.add_parser("lsp", help="start the read-only IDE hover server over stdio")
    _add_db_argument(lsp)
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
        metadata = _parse_key_values(args.metadata, "--metadata")
        snap = db.capture_snapshot(
            args.content, args.author, args.project, args.emotion, metadata
        )
        print("Snapshot created: {}".format(snap.snapshot_id))
        print("Project: {}".format(snap.project_context))
        if snap.emotional_markers:
            print("Emotions: " + ", ".join(sorted(snap.emotional_markers)))
        return 0

    if args.command == "branch":
        branch = db.add_branch(args.snapshot_id, args.content, args.reason)
        print("Branch added: {}".format(branch.branch_id))
        print("Snapshot: {}".format(args.snapshot_id))
        print("Reason: {}".format(branch.rejection_reason))
        return 0

    if args.command == "relate":
        db.add_relation(args.source_id, args.target_id, args.relation_type, args.note)
        print("Relation added: {} --[{}]--> {}".format(
            args.source_id, args.relation_type, args.target_id
        ))
        return 0

    if args.command == "timeline":
        snapshots = db.load_all_snapshots(args.project)
        if args.format == "json":
            print(db.export_json(args.project), end="")
            return 0
        if not snapshots:
            print("No snapshots found.")
            return 0
        title = "Timeline for project: {}".format(args.project) if args.project else "Timeline across all projects"
        print(title)
        for snap in snapshots:
            if args.format == "list":
                print("[{}] [{}] v{} — {}".format(
                    _format_time(snap.timestamp_created), snap.snapshot_id, snap.version, snap.content
                ))
                if snap.emotional_markers:
                    print("    emotions: " + ", ".join(sorted(snap.emotional_markers)))
                if snap.branches:
                    print("    rejected branches: {}".format(len(snap.branches)))
            else:
                print("* {} ({}) [v{}] — {}".format(
                    snap.snapshot_id, snap.project_context, snap.version, snap.content
                ))
                for relation in snap.relations:
                    print("  |-- {} -> {} ({})".format(
                        relation.relation_type, relation.target_id, relation.context_note
                    ))
                for branch in snap.branches:
                    print("  +-- [rejected] {} — reason: {}".format(
                        branch.content, branch.rejection_reason
                    ))
                if snap.emotional_markers:
                    print("  |-- emotions: " + ", ".join(sorted(snap.emotional_markers)))
        return 0

    if args.command == "evolve":
        if args.emotion:
            validate_emotion(args.emotion)
        snap = db.evolve(args.snapshot_id, args.new_content, args.expected_version)
        if args.emotion:
            db.mark_emotion(args.snapshot_id, args.emotion)
            snap = db.load_snapshot(args.snapshot_id) or snap
        print("Snapshot evolved: {} (version {})".format(snap.snapshot_id, snap.version))
        print("Updated timestamp: {}".format(snap.timestamp_modified))
        return 0

    if args.command == "show":
        snap = db.load_snapshot(args.snapshot_id)
        if snap is None:
            raise NotFoundError("snapshot not found: {}".format(args.snapshot_id))
        document = snap.to_dict()
        document["revisions"] = db.revision_history(args.snapshot_id)
        print(json.dumps(document, ensure_ascii=False, indent=2, sort_keys=True))
        return 0

    if args.command == "export":
        snapshots = db.load_all_snapshots(args.project)
        if args.format == "json":
            payload = db.export_json(args.project)
        elif args.format == "graphml":
            payload = db.export_graphml(args.project)
        elif args.format == "html":
            payload = render_timeline_html(snapshots)
        else:
            payload = render_graph_svg(snapshots)
        if args.output:
            _write_atomic(args.output, payload)
            print("Exported {} snapshots ({}) to {}".format(
                len(snapshots), args.format, args.output
            ))
        else:
            print(payload, end="" if payload.endswith("\n") else "\n")
        return 0

    if args.command == "backup":
        target = db.backup(args.output)
        print("Backup created: {}".format(target))
        return 0

    if args.command == "health":
        report = calculate_health(db.load_all_snapshots(args.project))
        print(json.dumps(report.to_dict(), ensure_ascii=False, indent=2, sort_keys=True))
        return 0

    if args.command == "risk":
        snapshot = db.load_snapshot(args.snapshot_id)
        if snapshot is None:
            raise NotFoundError("snapshot not found: {}".format(args.snapshot_id))
        report = assess_risk(snapshot, db.load_all_snapshots(snapshot.project_context))
        print(json.dumps(report.to_dict(), ensure_ascii=False, indent=2, sort_keys=True))
        return 0

    if args.command == "ghosts":
        found = find_ghosts(
            args.repo, args.inactive_days, storage=db, include_remote=args.include_remote
        )
        print(json.dumps([item.to_dict() for item in found], ensure_ascii=False, indent=2))
        return 0

    if args.command == "status":
        snapshot = db.set_metadata(args.snapshot_id, {"status": args.value})
        print("Snapshot {} status: {}".format(snapshot.snapshot_id, args.value))
        return 0

    if args.command == "git-bind":
        commit = bind_to_commit(db, args.snapshot_id, args.repo, args.commit)
        print(json.dumps(commit.to_dict(), ensure_ascii=False, indent=2))
        return 0

    if args.command == "git-log":
        commits = get_project_commits(args.repo, args.limit)
        print(json.dumps([item.to_dict() for item in commits], ensure_ascii=False, indent=2))
        return 0

    if args.command == "diff":
        old_snapshot = db.load_snapshot(args.old_snapshot_id)
        new_snapshot = db.load_snapshot(args.new_snapshot_id)
        if old_snapshot is None or new_snapshot is None:
            raise NotFoundError("both snapshot IDs must exist")
        changes = [item.to_dict() for item in analyze_logic_evolution(old_snapshot, new_snapshot)]
        if args.svg:
            _write_atomic(args.svg, render_evolution_svg([old_snapshot, new_snapshot]))
        print(json.dumps(changes, ensure_ascii=False, indent=2))
        return 0

    if args.command == "pact-check":
        snapshot = db.load_snapshot(args.snapshot_id)
        if snapshot is None:
            raise NotFoundError("snapshot not found: {}".format(args.snapshot_id))
        diff_text = Path(args.diff_path).expanduser().read_text(encoding="utf-8")
        deviations = _parse_key_values(args.deviation, "--deviation")
        violations = verify_pact_implementation(snapshot, diff_text, deviations)
        print(json.dumps([item.to_dict() for item in violations], ensure_ascii=False, indent=2))
        return 1 if any(item.severity == "critical" for item in violations) else 0

    if args.command == "audit-sign":
        entry = AuditTrail(db).sign_snapshot(args.snapshot_id, args.signer, _audit_key())
        print(json.dumps(entry.to_dict(), ensure_ascii=False, indent=2, sort_keys=True))
        return 0

    if args.command == "audit-verify":
        valid, message = AuditTrail(db).verify_chain(_audit_key())
        print(json.dumps({"valid": valid, "message": message}, ensure_ascii=False, indent=2))
        return 0 if valid else 1

    if args.command == "lsp":
        serve_lsp(db)
        return 0

    raise YnifedError("unsupported command: {}".format(args.command))


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        with Storage(args.db) as db:
            return _run(args, db)
    except (YnifedError, sqlite3.Error, OSError, ValueError, subprocess.SubprocessError) as exc:
        print("ynifed: error: {}".format(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
