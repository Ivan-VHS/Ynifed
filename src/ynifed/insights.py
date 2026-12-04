"""Deterministic decision-context analysis and read-only repository insights.

The checks in this module are evidence helpers, not semantic proof or ML predictions.
Git inspection is read-only. Destructive branch operations are intentionally absent.
"""
from __future__ import annotations

import html
import re
import subprocess
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any, Iterable

from .domain import Snapshot, ValidationError

_WORD = re.compile(r"[A-Za-z_][A-Za-z0-9_]{2,}|[А-Яа-яЁёІіЇїЄєҐґ]{3,}", re.UNICODE)
_STOP_WORDS = frozenset({
    "the", "and", "for", "with", "from", "that", "this", "into", "using",
    "should", "must", "will", "then", "than", "when", "where", "which",
    "это", "для", "или", "как", "при", "что", "если", "чтобы", "над", "под",
})


@dataclass(frozen=True, slots=True)
class PactFinding:
    severity: str
    code: str
    message: str
    evidence: str = ""

    def to_dict(self) -> dict[str, str]:
        return {"severity": self.severity, "code": self.code,
                "message": self.message, "evidence": self.evidence}


@dataclass(frozen=True, slots=True)
class LogicChange:
    change_type: str
    old_concept: str
    new_concept: str
    confidence_delta: float
    evidence: str

    def to_dict(self) -> dict[str, Any]:
        return {"type": self.change_type, "old_concept": self.old_concept,
                "new_concept": self.new_concept,
                "confidence_delta": self.confidence_delta,
                "evidence": self.evidence}


@dataclass(frozen=True, slots=True)
class ProjectSignals:
    project_context: str
    total_snapshots: int
    frustration_count: int
    breakthrough_count: int
    uncertainty_count: int
    frustration_ratio: float
    breakthrough_ratio: float
    module_frustration: dict[str, int]
    uncertainty_trend: tuple[dict[str, Any], ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "project_context": self.project_context,
            "total_snapshots": self.total_snapshots,
            "frustration_count": self.frustration_count,
            "breakthrough_count": self.breakthrough_count,
            "uncertainty_count": self.uncertainty_count,
            "frustration_ratio": self.frustration_ratio,
            "breakthrough_ratio": self.breakthrough_ratio,
            "module_frustration": dict(self.module_frustration),
            "uncertainty_trend": [dict(item) for item in self.uncertainty_trend],
            "interpretation": "aggregate markers only; not a health or burnout diagnosis",
        }


@dataclass(frozen=True, slots=True)
class RiskAssessment:
    risk_index: float
    risk_level: str
    risk_factors: tuple[str, ...]
    recommended_action: str
    method: str = "deterministic-rules-v1"

    def to_dict(self) -> dict[str, Any]:
        return {"risk_index": self.risk_index, "risk_level": self.risk_level,
                "risk_factors": list(self.risk_factors),
                "recommended_action": self.recommended_action, "method": self.method,
                "interpretation": "heuristic index, not a calibrated probability or ML prediction"}


@dataclass(frozen=True, slots=True)
class GhostBranch:
    branch_name: str
    last_commit_timestamp: int
    commit_sha: str
    associated_snapshot_id: str | None
    days_inactive: int
    reason: str

    def to_dict(self) -> dict[str, Any]:
        return {"branch_name": self.branch_name,
                "last_commit_timestamp": self.last_commit_timestamp,
                "commit_sha": self.commit_sha,
                "associated_snapshot_id": self.associated_snapshot_id,
                "days_inactive": self.days_inactive, "reason": self.reason}


def _tokens(text: str) -> set[str]:
    return {token.casefold() for token in _WORD.findall(text)
            if token.casefold() not in _STOP_WORDS}


def evaluate_covenant(snapshot: Snapshot, diff: str,
                      linked_snapshot_id: str | None) -> list[PactFinding]:
    """Check an explicit snapshot link and provide lexical intent hints.

    Missing concepts are advisory: a code diff may implement an idea without
    repeating its prose vocabulary. This result MUST NOT be used as an
    autonomous merge blocker.
    """
    findings: list[PactFinding] = []
    if linked_snapshot_id != snapshot.snapshot_id:
        findings.append(PactFinding(
            "review", "snapshot-link-mismatch",
            "The supplied code change is not linked to the requested snapshot.",
            f"expected={snapshot.snapshot_id}; received={linked_snapshot_id or 'none'}",
        ))
        return findings

    concepts = _tokens(snapshot.content)
    if not concepts:
        return findings
    changed = _tokens(diff)
    matched = sorted(concepts & changed)
    missing = sorted(concepts - changed)
    coverage = len(matched) / len(concepts)
    if missing:
        findings.append(PactFinding(
            "warning", "intent-terms-not-observed",
            f"{len(missing)} decision terms were not found literally in the diff; "
            "review manually because lexical matching is not semantic analysis.",
            ", ".join(missing[:12]),
        ))
    if coverage < 0.2:
        findings.append(PactFinding(
            "review", "low-lexical-coverage",
            "The diff has low literal overlap with the snapshot description.",
            f"coverage={coverage:.3f}; matched={len(matched)}; concepts={len(concepts)}",
        ))
    if not findings:
        findings.append(PactFinding(
            "info", "intent-link-present",
            "Snapshot link is present and selected terms occur in the diff.",
            f"lexical_coverage={coverage:.3f}; this is not proof of implementation equivalence",
        ))
    return findings


def analyze_logic_evolution(old: Snapshot, new: Snapshot) -> dict[str, Any]:
    """Compare two snapshot texts and decision markers using deterministic heuristics."""
    old_text = " ".join(old.content.casefold().split())
    new_text = " ".join(new.content.casefold().split())
    similarity = SequenceMatcher(a=old_text, b=new_text, autojunk=False).ratio()
    changes: list[LogicChange] = []

    if "uncertainty" in old.emotional_markers and "confidence" in new.emotional_markers:
        changes.append(LogicChange("refinement", "uncertain decision",
                                   "decision recorded with confidence", 1.0,
                                   "emotion markers changed from uncertainty to confidence"))
    if "breakthrough" in old.emotional_markers and "frustration" in new.emotional_markers:
        changes.append(LogicChange("pivot", "previous breakthrough",
                                   "later state records frustration", -0.8,
                                   "emotion markers changed from breakthrough to frustration"))
    if any(rel.target_id == old.snapshot_id and rel.relation_type == "contradicts"
           for rel in new.relations):
        changes.append(LogicChange("contradiction", old.content[:80], new.content[:80], -0.5,
                                   "explicit contradicts relation"))
    if similarity < 0.3:
        changes.append(LogicChange("pivot", old.content[:80], new.content[:80], 0.0,
                                   f"low lexical sequence similarity={similarity:.3f}"))
    elif similarity > 0.8 and len(new_text) > len(old_text):
        changes.append(LogicChange("expansion", old.content[:80], new.content[:80], 0.2,
                                   f"high lexical similarity with longer text={similarity:.3f}"))
    if not changes:
        changes.append(LogicChange("revision", old.content[:80], new.content[:80], 0.0,
                                   f"no named transition rule matched; lexical similarity={similarity:.3f}"))
    return {"old_snapshot_id": old.snapshot_id, "new_snapshot_id": new.snapshot_id,
            "lexical_similarity": similarity, "analysis_method": "difflib-sequence-matcher",
            "changes": [item.to_dict() for item in changes],
            "limitation": "lexical/marker heuristic; it does not establish semantic equivalence"}


def aggregate_project_signals(snapshots: Iterable[Snapshot],
                              project_context: str) -> ProjectSignals:
    items = list(snapshots)
    total = len(items)
    frustration = sum("frustration" in item.emotional_markers for item in items)
    breakthrough = sum("breakthrough" in item.emotional_markers for item in items)
    uncertainty = sum("uncertainty" in item.emotional_markers for item in items)
    modules: dict[str, int] = {}
    weekly: dict[str, list[int]] = {}
    for item in items:
        if "frustration" in item.emotional_markers:
            module = item.metadata.get("module", "").strip()
            if module:
                modules[module] = modules.get(module, 0) + 1
        try:
            iso = datetime.fromtimestamp(
                item.timestamp_created / 1_000_000, tz=timezone.utc
            ).isocalendar()
            week_key = f"{iso.year:04d}-W{iso.week:02d}"
        except (OverflowError, OSError, ValueError):
            week_key = "unknown"
        aggregate = weekly.setdefault(week_key, [0, 0])
        aggregate[0] += 1
        aggregate[1] += "uncertainty" in item.emotional_markers
    uncertainty_trend = tuple(
        {
            "week": week,
            "snapshots": values[0],
            "uncertainty_count": values[1],
            "uncertainty_ratio": values[1] / values[0] if values[0] else 0.0,
        }
        for week, values in sorted(weekly.items())
    )
    return ProjectSignals(
        project_context=project_context, total_snapshots=total,
        frustration_count=frustration, breakthrough_count=breakthrough,
        uncertainty_count=uncertainty,
        frustration_ratio=frustration / total if total else 0.0,
        breakthrough_ratio=breakthrough / total if total else 0.0,
        module_frustration=dict(sorted(modules.items(), key=lambda item: (-item[1], item[0]))),
        uncertainty_trend=uncertainty_trend,
    )


def render_project_signals_html(report: ProjectSignals) -> str:
    """Render a self-contained dashboard of aggregate decision markers."""
    weekly_rows = "".join(
        "<tr><td>" + html.escape(str(item["week"])) + "</td><td>"
        + str(item["snapshots"]) + "</td><td>"
        + str(item["uncertainty_count"]) + "</td><td>"
        + f"{float(item['uncertainty_ratio']):.1%}</td></tr>"
        for item in report.uncertainty_trend
    ) or '<tr><td colspan="4">No weekly data</td></tr>'
    module_rows = "".join(
        "<tr><td>" + html.escape(name) + "</td><td>" + str(count) + "</td></tr>"
        for name, count in report.module_frustration.items()
    ) or '<tr><td colspan="2">No module markers</td></tr>'
    project = html.escape(report.project_context)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ynifed decision signals — {project}</title>
<style>
:root {{ color-scheme: light dark; font-family: system-ui, sans-serif; }}
body {{ max-width: 960px; margin: 3rem auto; padding: 0 1.25rem; line-height: 1.5; }}
.metrics {{ display: grid; grid-template-columns: repeat(auto-fit,minmax(150px,1fr)); gap: 1rem; }}
.metric, section {{ border: 1px solid #8886; border-radius: .75rem; padding: 1rem; margin: 1rem 0; }}
.metric strong {{ display:block; font-size:1.6rem; }}
table {{ border-collapse: collapse; width:100%; }}
th,td {{ text-align:left; padding:.55rem; border-bottom:1px solid #8885; }}
small {{ opacity:.75; }}
</style>
</head>
<body>
<h1>Decision signals: {project}</h1>
<p>Aggregate snapshot markers and their evolution over time.</p>
<div class="metrics">
<div class="metric"><small>Snapshots</small><strong>{report.total_snapshots}</strong></div>
<div class="metric"><small>Frustration markers</small><strong>{report.frustration_count}</strong><span>{report.frustration_ratio:.1%}</span></div>
<div class="metric"><small>Breakthrough markers</small><strong>{report.breakthrough_count}</strong><span>{report.breakthrough_ratio:.1%}</span></div>
<div class="metric"><small>Uncertainty markers</small><strong>{report.uncertainty_count}</strong></div>
</div>
<section><h2>Weekly uncertainty trend</h2>
<table><thead><tr><th>UTC week</th><th>Snapshots</th><th>Uncertainty</th><th>Ratio</th></tr></thead>
<tbody>{weekly_rows}</tbody></table></section>
<section><h2>Modules with frustration markers</h2>
<table><thead><tr><th>Module</th><th>Count</th></tr></thead><tbody>{module_rows}</tbody></table></section>
<p><small>These are aggregate self-reported markers attached to snapshots. They are not measures of team health, burnout, individual wellbeing, productivity or performance.</small></p>
</body>
</html>
"""


def render_logic_evolution_svg(report: dict[str, Any]) -> str:
    """Render a neutral SVG map of deterministic logic-change observations."""
    changes = report.get("changes", [])
    if not isinstance(changes, list):
        raise ValidationError("logic-diff changes must be a list")
    width = max(640, len(changes) * 300 + 80)
    height = 240
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" role="img" '
        f'aria-label="Decision logic evolution" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">',
        '<title>Decision logic evolution</title>',
        '<rect x="1" y="1" width="99.8%" height="99%" fill="none" stroke="currentColor"/>',
    ]
    for index, change in enumerate(changes):
        x = 40 + index * 300
        parts.append(
            f'<rect x="{x}" y="46" width="260" height="145" rx="10" '
            'fill="none" stroke="currentColor"/>'
        )
        if index:
            parts.append(
                f'<path d="M {x - 40} 118 L {x} 118" stroke="currentColor" '
                'fill="none" stroke-width="2"/>'
            )
        values = [
            str(change.get("type", "change")),
            str(change.get("old_concept", ""))[:52],
            str(change.get("new_concept", ""))[:52],
            f"confidence delta: {float(change.get('confidence_delta', 0.0)):+.2f}",
        ]
        for line_index, value in enumerate(values):
            y = 76 + line_index * 30
            parts.append(
                f'<text x="{x + 14}" y="{y}" font-size="13" '
                f'fill="currentColor">{html.escape(value)}</text>'
            )
    if not changes:
        parts.append('<text x="40" y="60" fill="currentColor">No logic changes reported</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def assess_architecture_risk(snapshot: Snapshot, history: Iterable[Snapshot],
                             now_us: int | None = None) -> RiskAssessment:
    """Produce a transparent rules-based risk index, never a probability."""
    now = now_us if now_us is not None else time.time_ns() // 1_000
    recent_window_us = 7 * 24 * 60 * 60 * 1_000_000
    recent = [item for item in history
              if item.project_context == snapshot.project_context
              and 0 <= now - item.timestamp_created <= recent_window_us]
    score = 0.0
    factors: list[str] = []
    if "uncertainty" in snapshot.emotional_markers and snapshot.version == 1:
        score += 0.3
        factors.append("initial snapshot is marked uncertainty (+0.30)")
    if len(recent) > 5:
        score += 0.4
        factors.append(f"{len(recent)} snapshots were created in the last seven days (+0.40)")
    contradictions = sum(item.relation_type == "contradicts" for item in snapshot.relations)
    if contradictions:
        score += 0.3
        factors.append(f"{contradictions} explicit contradiction relation(s) (+0.30)")
    score = min(1.0, score)
    if score > 0.7:
        level, action = "high", "Create a bounded prototype and request focused architecture review."
    elif score > 0.4:
        level, action = "moderate", "Request an additional architecture review before broad implementation."
    else:
        level, action = "low", "Continue while preserving the decision context and tests."
    return RiskAssessment(score, level, tuple(factors), action)


def inspect_git_branches(repo_path: str | Path, storage: Any, stale_days: int = 90,
                         now_seconds: int | None = None,
                         protected_branches: Iterable[str] = ()) -> list[GhostBranch]:
    """List stale/abandoned branch candidates without modifying the repository."""
    if stale_days < 1:
        raise ValueError("stale_days must be at least 1")
    root = Path(repo_path).expanduser().resolve()
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "for-each-ref",
             "--format=%(refname:short)%09%(committerdate:unix)%09%(objectname)",
             "refs/heads"],
            check=True, capture_output=True, text=True, timeout=30,
        )
        current_result = subprocess.run(
            ["git", "-C", str(root), "branch", "--show-current"],
            check=True, capture_output=True, text=True, timeout=15,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise ValidationError(f"cannot inspect Git repository at {root}: {exc}") from exc
    now = now_seconds if now_seconds is not None else int(time.time())
    current_branch = current_result.stdout.strip()
    protected = {"main", "master"} | set(protected_branches)
    candidates: list[GhostBranch] = []
    for line in result.stdout.splitlines():
        parts = line.split("\t")
        if len(parts) != 3:
            continue
        name, timestamp_raw, sha = parts
        if name == current_branch or name in protected:
            continue
        try:
            last_commit = int(timestamp_raw)
        except ValueError:
            continue
        days = max(0, (now - last_commit) // 86_400)
        try:
            message = subprocess.run(
                ["git", "-C", str(root), "show", "-s", "--format=%B", sha],
                check=True, capture_output=True, text=True, timeout=15,
            ).stdout
        except (OSError, subprocess.SubprocessError) as exc:
            raise ValidationError(f"cannot read commit metadata for branch {name!r}: {exc}") from exc
        match = re.search(r"(?im)^(?:Ynifed-Snapshot-ID|Snapshot-ID):\s*([0-9a-f]{32})\s*$", message)
        snapshot_id = match.group(1) if match else None
        if snapshot_id:
            snapshot = storage.load_snapshot(snapshot_id)
            status = storage.get_lifecycle_status(snapshot_id) if snapshot else None
            if snapshot is not None and status == "abandoned":
                candidates.append(GhostBranch(name, last_commit, sha, snapshot_id, days,
                                               "linked snapshot is marked abandoned"))
        elif days >= stale_days:
            candidates.append(GhostBranch(name, last_commit, sha, None, days,
                                           f"unlinked branch inactive for at least {stale_days} days"))
    return sorted(candidates, key=lambda item: (-item.days_inactive, item.branch_name))
