"""Read-only Git branch hygiene inspection."""
from __future__ import annotations

import subprocess
import time
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class GhostBranch:
    branch_name: str
    last_commit_date: int
    days_inactive: int

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def find_ghosts(
    repo_path: str | Path,
    inactive_days: int = 90,
    now: int | None = None,
) -> list[GhostBranch]:
    """Find stale local branches. This function never deletes or modifies refs."""
    if inactive_days < 1:
        raise ValueError("inactive_days must be at least 1")
    root = Path(repo_path).expanduser().resolve()
    timestamp = int(time.time()) if now is None else int(now)
    result = subprocess.run(
        ["git", "-C", str(root), "for-each-ref",
         "--format=%(refname:short)%09%(committerdate:unix)", "refs/heads"],
        check=True, capture_output=True, text=True,
    )
    ghosts: list[GhostBranch] = []
    for line in result.stdout.splitlines():
        if not line.strip():
            continue
        branch, separator, raw_timestamp = line.partition("\t")
        if not separator or not raw_timestamp.strip():
            continue
        committed_at = int(raw_timestamp.strip())
        inactive_for = max(0, (timestamp - committed_at) // 86400)
        if inactive_for > inactive_days:
            ghosts.append(GhostBranch(branch, committed_at, inactive_for))
    return sorted(ghosts, key=lambda item: (-item.days_inactive, item.branch_name))
