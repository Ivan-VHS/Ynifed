"""Read-only Git branch hygiene inspection."""
from __future__ import annotations

import subprocess
import time
from dataclasses import asdict, dataclass
from pathlib import Path

from .storage import Storage


@dataclass(frozen=True, slots=True)
class GhostBranch:
    branch_name: str
    last_commit_date: int
    days_inactive: int
    associated_snapshot_id: str | None = None
    reason: str = "inactive"

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def find_ghosts(
    repo_path: str | Path,
    inactive_days: int = 90,
    now: int | None = None,
    storage: Storage | None = None,
    include_remote: bool = False,
) -> list[GhostBranch]:
    """List stale or explicitly abandoned refs. Never deletes or edits Git refs."""
    if inactive_days < 1:
        raise ValueError("inactive_days must be at least 1")
    root = Path(repo_path).expanduser().resolve()
    timestamp = int(time.time()) if now is None else int(now)
    refs = ["refs/heads"]
    if include_remote:
        refs.append("refs/remotes")
    result = subprocess.run(
        [
            "git", "-C", str(root), "for-each-ref",
            "--format=%(refname:short)%09%(objectname)%09%(committerdate:unix)",
            *refs,
        ],
        check=True, capture_output=True, text=True,
    )
    ghosts: list[GhostBranch] = []
    for line in result.stdout.splitlines():
        if not line.strip():
            continue
        parts = line.split("\t", 2)
        if len(parts) != 3:
            continue
        name, commit_hash, raw_timestamp = parts
        if not raw_timestamp.strip():
            continue
        committed_at = int(raw_timestamp)
        inactive_for = max(0, (timestamp - committed_at) // 86400)
        associated_id = None
        abandoned = False
        if storage is not None:
            for snapshot in storage.find_snapshots_for_commit(commit_hash):
                associated_id = snapshot.snapshot_id
                abandoned = snapshot.metadata.get("status", "").casefold() == "abandoned"
                if not abandoned:
                    abandoned = any(
                        "abandoned" in branch.rejection_reason.casefold()
                        for branch in snapshot.branches
                    )
                if abandoned:
                    break
        if abandoned or inactive_for > inactive_days:
            ghosts.append(GhostBranch(
                branch_name=name,
                last_commit_date=committed_at,
                days_inactive=inactive_for,
                associated_snapshot_id=associated_id,
                reason="abandoned-snapshot" if abandoned else "inactive",
            ))
    return sorted(
        ghosts,
        key=lambda item: (-item.days_inactive, item.branch_name),
    )
