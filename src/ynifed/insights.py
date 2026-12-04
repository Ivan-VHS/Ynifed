"""Deterministic decision-context analysis and read-only repository insights.

The checks in this module are evidence helpers, not semantic proof or ML predictions.
Git inspection is read-only. Destructive branch operations are intentionally absent.
"""
from __future__ import annotations

import re
import subprocess
import time
from dataclasses import dataclass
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
    for item in items:
        if "frustration" in item.emotional_markers:
            module = item.metadata.get("module", "").strip()
            if module:
                modules[module] = modules.get(module, 0) + 1
    return ProjectSignals(
        project_context=project_context, total_snapshots=total,
        frustration_count=frustration, breakthrough_count=breakthrough,
        uncertainty_count=uncertainty,
        frustration_ratio=frustration / total if total else 0.0,
        breakthrough_ratio=breakthrough / total if total else 0.0,
        module_frustration=dict(sorted(modules.items(), key=lambda item: (-item[1], item[0]))),
    )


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
