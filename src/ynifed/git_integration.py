"""Safe Git integration for snapshot-to-commit traceability."""
from __future__ import annotations

import re
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path

from .domain import NotFoundError, ValidationError
from .storage import Storage


@dataclass(frozen=True, slots=True)
class GitCommit:
    commit_hash: str
    subject: str
    committed_at: int

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def _git(repo_path: str | Path, *arguments: str) -> str:
    root = Path(repo_path).expanduser().resolve()
    result = subprocess.run(
        ["git", "-C", str(root), *arguments],
        check=True, capture_output=True, text=True,
    )
    return result.stdout.strip()


def resolve_commit(repo_path: str | Path, commit_ref: str = "HEAD") -> str:
    """Resolve a user-supplied ref to a full commit hash without shell interpolation."""
    if not commit_ref or commit_ref.startswith("-"):
        raise ValidationError("commit reference is invalid")
    return _git(repo_path, "rev-parse", "--verify", "{}^{{commit}}".format(commit_ref))


def bind_to_commit(
    storage: Storage,
    snapshot_id: str,
    repo_path: str | Path,
    commit_ref: str = "HEAD",
) -> GitCommit:
    root = Path(repo_path).expanduser().resolve()
    commit_hash = resolve_commit(root, commit_ref)
    details = _git(root, "show", "-s", "--format=%ct%x09%s", commit_hash)
    timestamp, separator, subject = details.partition("\t")
    if not separator:
        raise ValidationError("Git returned an invalid commit description")
    storage.bind_git_commit(snapshot_id, str(root), commit_hash)
    return GitCommit(commit_hash, subject, int(timestamp))


def get_project_commits(
    repo_path: str | Path,
    limit: int = 100,
) -> list[GitCommit]:
    if limit < 1 or limit > 10000:
        raise ValidationError("commit limit must be between 1 and 10000")
    output = _git(
        repo_path, "log", "--all", "-n", str(limit),
        "--format=%H%x09%ct%x09%s",
    )
    commits: list[GitCommit] = []
    for line in output.splitlines():
        parts = line.split("\t", 2)
        if len(parts) == 3:
            commits.append(GitCommit(parts[0], parts[2], int(parts[1])))
    return commits


def snapshot_id_from_commit_message(message: str) -> str | None:
    match = re.search(
        r"(?im)^\s*Ynifed-Snapshot:\s*([a-f0-9]{16,64})\s*$",
        message,
    )
    return match.group(1) if match else None


def find_snapshots_for_commit(
    storage: Storage,
    repo_path: str | Path,
    commit_hash: str,
) -> list:
    root = Path(repo_path).expanduser().resolve()
    full_hash = resolve_commit(root, commit_hash)
    matches = storage.find_snapshots_for_commit(full_hash)
    message = _git(root, "log", "-1", "--format=%B", full_hash)
    trailer_id = snapshot_id_from_commit_message(message)
    if trailer_id:
        snapshot = storage.load_snapshot(trailer_id)
        if snapshot is not None and all(item.snapshot_id != trailer_id for item in matches):
            matches.append(snapshot)
    return matches
