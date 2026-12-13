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
from .archive import write_evs
from .domain import NotFoundError, YnifedError
from .lsp import serve_lsp
from .insights import (
    aggregate_project_signals, analyze_logic_evolution, assess_architecture_risk,
    evaluate_covenant, inspect_git_branches, render_logic_evolution_svg,
    render_project_signals_html,
)
from .storage import Storage
from .workbench import capture_decision, evolve_decision, list_decisions, load_decision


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

    status = commands.add_parser("status", help="change a decision lifecycle state")
    status.add_argument("snapshot_id")
    status.add_argument("new_status", choices=("proposed", "active", "accepted", "abandoned", "superseded"))
    status.add_argument("--reason", default="")
    _add_db_argument(status)

    context_bind = commands.add_parser("context-bind", help="map a source range to a decision")
    context_bind.add_argument("snapshot_id")
    context_bind.add_argument("file_path")
    context_bind.add_argument("start_line", type=int)
    context_bind.add_argument("end_line", type=int)
    context_bind.add_argument("--kind", default="decision")
    _add_db_argument(context_bind)

    context_at = commands.add_parser("context-at", help="find decisions attached to a source line")
    context_at.add_argument("file_path")
    context_at.add_argument("line", type=int)
    _add_db_argument(context_at)

    logic_diff = commands.add_parser("logic-diff", help="compare two decision snapshots")
    logic_diff.add_argument("old_snapshot_id")
    logic_diff.add_argument("new_snapshot_id")
    logic_diff.add_argument("--format", choices=("json", "svg"), default="json")
    logic_diff.add_argument("--output")
    _add_db_argument(logic_diff)

    covenant = commands.add_parser("covenant-check", help="compare a diff with its linked decision")
    covenant.add_argument("snapshot_id")
    covenant.add_argument("--diff", required=True, help="path to a unified diff text file")
    covenant.add_argument("--linked-snapshot-id")
    _add_db_argument(covenant)

    ghosts = commands.add_parser("ghost-branches", help="list stale Git branch candidates (read-only)")
    ghosts.add_argument("--repo", default=".")
    ghosts.add_argument("--stale-days", type=int, default=90)
    ghosts.add_argument("--protected-branch", action="append", default=[],
                        help="branch name to exclude; may be repeated")
    _add_db_argument(ghosts)

    signals = commands.add_parser("signals", help="summarize aggregate project decision markers")
    signals.add_argument("--project")
    signals.add_argument("--format", choices=("json", "html"), default="json")
    signals.add_argument("--output")
    _add_db_argument(signals)

    risk = commands.add_parser("risk", help="assess a decision using transparent heuristic rules")
    risk.add_argument("snapshot_id")
    _add_db_argument(risk)

    ide_server = commands.add_parser("ide-server", help="serve decision context to LSP-compatible editors")
    ide_server.add_argument("--root", default=".", help="repository root for file URI mapping")
    _add_db_argument(ide_server)

    audit = commands.add_parser("audit", help="seal or verify the decision audit chain")
    audit_commands = audit.add_subparsers(dest="audit_action", required=True)
    audit_seal = audit_commands.add_parser("seal", help="seal one snapshot revision")
    audit_seal.add_argument("snapshot_id")
    _add_db_argument(audit_seal)
    audit_seal_all = audit_commands.add_parser("seal-all", help="seal unsealed project revisions")
    audit_seal_all.add_argument("--project")
    _add_db_argument(audit_seal_all)
    audit_verify = audit_commands.add_parser("verify", help="verify the stored SHA-256 chain")
    _add_db_argument(audit_verify)
    audit_sign = audit_commands.add_parser("sign", help="GPG-sign the current audit entry for a snapshot")
    audit_sign.add_argument("snapshot_id")
    audit_sign.add_argument("--key-id", required=True)
    _add_db_argument(audit_sign)
    audit_verify_signatures = audit_commands.add_parser(
        "verify-signatures", help="verify all stored GPG audit signatures"
    )
    _add_db_argument(audit_verify_signatures)

    archive = commands.add_parser("archive", help="write one snapshot to EVSP binary format")
    archive.add_argument("snapshot_id")
    archive.add_argument("--output", required=True)
    _add_db_argument(archive)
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
        result = capture_decision(db, args.content, args.author, args.project, args.emotion)
        snap = result["snapshot"]
        print(f"Snapshot created: {snap['snapshot_id']}")
        print(f"Project: {snap['project_context']}")
        if snap["emotional_markers"]:
            print("Emotions: " + ", ".join(sorted(snap["emotional_markers"])))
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
        snapshots = list_decisions(db, args.project)["snapshots"]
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
        result = evolve_decision(db, args.snapshot_id, args.new_content,
                                 args.expected_version, args.emotion)
        snap = result["snapshot"]
        print(f"Snapshot evolved: {snap['snapshot_id']} (version {snap['version']})")
        print(f"Updated timestamp: {snap['timestamp_modified']}")
        return 0

    if args.command == "show":
        result = load_decision(db, args.snapshot_id)
        document = result["snapshot"]
        document["revisions"] = result["revisions"]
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

    if args.command == "ide-server":
        return serve_lsp(db, args.root)

    if args.command == "status":
        previous = db.set_lifecycle_status(args.snapshot_id, args.new_status, args.reason)
        print(json.dumps({"snapshot_id": args.snapshot_id, "lifecycle_status": previous},
                         ensure_ascii=False, indent=2))
        return 0

    if args.command == "context-bind":
        result = db.bind_context(args.snapshot_id, args.file_path, args.start_line,
                                 args.end_line, args.kind)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    if args.command == "context-at":
        results = db.contexts_for_line(args.file_path, args.line)
        document = [{
            "snapshot": item["snapshot"].to_dict(),
            "file_path": item["file_path"], "start_line": item["start_line"],
            "end_line": item["end_line"], "context_kind": item["context_kind"],
        } for item in results]
        print(json.dumps(document, ensure_ascii=False, indent=2))
        return 0

    if args.command == "logic-diff":
        old = db.load_snapshot(args.old_snapshot_id)
        new = db.load_snapshot(args.new_snapshot_id)
        if old is None or new is None:
            raise NotFoundError("both snapshot IDs must exist")
        report = analyze_logic_evolution(old, new)
        document = (render_logic_evolution_svg(report) if args.format == "svg"
                    else json.dumps(report, ensure_ascii=False, indent=2))
        if args.output:
            _write_atomic(args.output, document)
            print(f"Logic evolution exported: {args.output}")
        else:
            print(document)
        return 0

    if args.command == "covenant-check":
        snap = db.load_snapshot(args.snapshot_id)
        if snap is None:
            raise NotFoundError(f"snapshot not found: {args.snapshot_id}")
        diff_text = Path(args.diff).expanduser().read_text(encoding="utf-8")
        findings = evaluate_covenant(snap, diff_text, args.linked_snapshot_id)
        print(json.dumps({
            "snapshot_id": snap.snapshot_id,
            "findings": [item.to_dict() for item in findings],
            "mode": "advisory; lexical checks do not prove implementation equivalence",
        }, ensure_ascii=False, indent=2))
        return 0

    if args.command == "ghost-branches":
        candidates = inspect_git_branches(
            args.repo, db, stale_days=args.stale_days,
            protected_branches=args.protected_branch,
        )
        print(json.dumps({"read_only": True, "candidates": [item.to_dict() for item in candidates]},
                         ensure_ascii=False, indent=2))
        return 0

    if args.command == "signals":
        snapshots = db.load_all_snapshots(args.project)
        label = args.project or "all-projects"
        report = aggregate_project_signals(snapshots, label)
        document = (render_project_signals_html(report) if args.format == "html"
                    else json.dumps(report.to_dict(), ensure_ascii=False, indent=2))
        if args.output:
            _write_atomic(args.output, document)
            print(f"Project signals exported: {args.output}")
        else:
            print(document)
        return 0

    if args.command == "risk":
        snap = db.load_snapshot(args.snapshot_id)
        if snap is None:
            raise NotFoundError(f"snapshot not found: {args.snapshot_id}")
        history = db.load_all_snapshots(snap.project_context)
        report = assess_architecture_risk(snap, history)
        print(json.dumps(report.to_dict(), ensure_ascii=False, indent=2))
        return 0

    if args.command == "audit":
        if args.audit_action == "seal":
            result = db.seal_snapshot(args.snapshot_id)
        elif args.audit_action == "seal-all":
            result = db.seal_unsealed_snapshots(args.project)
        elif args.audit_action == "sign":
            sealed = db.seal_snapshot(args.snapshot_id)
            signed = db.sign_audit_entry(sealed["sequence"], args.key_id)
            result = {key: value for key, value in signed.items()
                      if key != "signature_armored"}
        elif args.audit_action == "verify-signatures":
            result = db.verify_audit_signatures()
        else:
            result = db.verify_audit_chain()
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    if args.command == "archive":
        snap = db.load_snapshot(args.snapshot_id)
        if snap is None:
            raise NotFoundError(f"snapshot not found: {args.snapshot_id}")
        target = write_evs(snap, args.output)
        print(json.dumps({"snapshot_id": snap.snapshot_id, "archive": str(target),
                          "format": "EVSP", "version": 1}, ensure_ascii=False, indent=2))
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
