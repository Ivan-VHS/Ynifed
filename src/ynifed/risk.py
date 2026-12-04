"""Weighted architecture-risk heuristics; no trained ML model is used."""
from __future__ import annotations

import time
from dataclasses import asdict, dataclass
from typing import Iterable

from .domain import Snapshot


@dataclass(frozen=True, slots=True)
class RiskAssessment:
    risk_score: float
    risk_factors: tuple[str, ...]
    recommended_action: str

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def assess_risk(
    new_snapshot: Snapshot,
    history: Iterable[Snapshot],
    now_us: int | None = None,
) -> RiskAssessment:
    """Return a 0..1 heuristic score, not a calibrated probability of failure."""
    current_time = time.time_ns() // 1_000 if now_us is None else int(now_us)
    snapshots = list(history)
    recent = [
        snap for snap in snapshots
        if snap.project_context == new_snapshot.project_context
        and 0 <= current_time - snap.timestamp_created <= 7 * 86400 * 1_000_000
    ]
    score = 0.0
    factors: list[str] = []

    if "uncertainty" in new_snapshot.emotional_markers and new_snapshot.version == 1:
        score += 0.3
        factors.append("High uncertainty in the initial snapshot")
    if len(recent) > 5:
        score += 0.4
        factors.append("High snapshot activity in the previous seven days")

    contradictions = any(
        relation.relation_type == "contradicts"
        for relation in new_snapshot.relations
    ) or any(
        relation.relation_type == "contradicts"
        and relation.target_id == new_snapshot.snapshot_id
        for snap in snapshots for relation in snap.relations
    )
    if contradictions:
        score += 0.3
        factors.append("Contradictory decisions are present in the graph")

    score = min(1.0, score)
    if score > 0.7:
        action = "Create a prototype (Spike) before full implementation"
    elif score > 0.4:
        action = "Request an additional architecture-focused review"
    else:
        action = "Low heuristic risk; continue with normal verification"
    return RiskAssessment(round(score, 3), tuple(factors), action)
