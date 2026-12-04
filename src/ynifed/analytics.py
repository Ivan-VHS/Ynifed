"""Project-level aggregation of self-reported snapshot markers."""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from typing import Iterable

from .domain import Snapshot


@dataclass(frozen=True, slots=True)
class ProjectHealth:
    total_snapshots: int
    frustration_ratio: float
    breakthrough_ratio: float
    uncertainty_trend: tuple[dict[str, object], ...]
    hot_modules: dict[str, int]

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def calculate_health(snapshots: Iterable[Snapshot]) -> ProjectHealth:
    """Aggregate voluntary markers; this is not a burnout or employee diagnosis."""
    items = list(snapshots)
    total = len(items)
    frustration_count = sum("frustration" in snap.emotional_markers for snap in items)
    breakthrough_count = sum("breakthrough" in snap.emotional_markers for snap in items)
    modules: Counter[str] = Counter()
    weekly: dict[str, dict[str, int]] = defaultdict(lambda: {"snapshots": 0, "uncertainty": 0})

    for snap in items:
        module = snap.metadata.get("module", "").strip()
        if module and "frustration" in snap.emotional_markers:
            modules[module] += 1
        day = datetime.fromtimestamp(
            snap.timestamp_created / 1_000_000, tz=timezone.utc
        ).date()
        week_start = day - timedelta(days=day.weekday())
        week_key = week_start.isoformat()
        weekly[week_key]["snapshots"] += 1
        if "uncertainty" in snap.emotional_markers:
            weekly[week_key]["uncertainty"] += 1

    trend = tuple(
        {
            "week_start": key,
            "snapshots": values["snapshots"],
            "uncertainty_count": values["uncertainty"],
            "uncertainty_ratio": values["uncertainty"] / values["snapshots"],
        }
        for key, values in sorted(weekly.items())
    )
    return ProjectHealth(
        total_snapshots=total,
        frustration_ratio=frustration_count / total if total else 0.0,
        breakthrough_ratio=breakthrough_count / total if total else 0.0,
        uncertainty_trend=trend,
        hot_modules=dict(sorted(modules.items(), key=lambda pair: (-pair[1], pair[0]))),
    )
