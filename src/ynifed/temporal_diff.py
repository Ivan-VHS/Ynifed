"""Reproducible lexical comparison and SVG rendering for snapshot history."""
from __future__ import annotations

import html
import re
from dataclasses import asdict, dataclass

from .domain import Snapshot

_TOKEN = re.compile(r"[^\W_]+(?:[-'][^\W_]+)*", re.UNICODE)


@dataclass(frozen=True, slots=True)
class LogicChange:
    type: str
    old_concept: str
    new_concept: str
    confidence_delta: float = 0.0

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def _tokens(value: str) -> set[str]:
    return {token.casefold() for token in _TOKEN.findall(value)}


def lexical_similarity(old_content: str, new_content: str) -> float:
    """Jaccard similarity over normalized word sets, not semantic similarity."""
    old_tokens = _tokens(old_content)
    new_tokens = _tokens(new_content)
    union = old_tokens | new_tokens
    return len(old_tokens & new_tokens) / len(union) if union else 1.0


def analyze_logic_evolution(old_snapshot: Snapshot, new_snapshot: Snapshot) -> list[LogicChange]:
    """Classify likely changes using lexical overlap and declared emotion markers."""
    changes: list[LogicChange] = []
    old_emotions = old_snapshot.emotional_markers
    new_emotions = new_snapshot.emotional_markers

    if "uncertainty" in old_emotions and "confidence" in new_emotions:
        changes.append(LogicChange(
            "refinement", "Uncertain decision", "More confident decision", 0.2
        ))
    if "breakthrough" in old_emotions and "frustration" in new_emotions:
        changes.append(LogicChange(
            "pivot", "Previously promising direction", "Potential dead end", -0.2
        ))

    if old_snapshot.content != new_snapshot.content:
        similarity = lexical_similarity(old_snapshot.content, new_snapshot.content)
        old_tokens = _tokens(old_snapshot.content)
        new_tokens = _tokens(new_snapshot.content)
        if similarity < 0.3:
            changes.append(LogicChange(
                "pivot", old_snapshot.content[:80], new_snapshot.content[:80], 0.0
            ))
        elif similarity > 0.8 and len(new_tokens) > len(old_tokens) * 1.2:
            changes.append(LogicChange(
                "expansion", old_snapshot.content[:80], new_snapshot.content[:80], 0.1
            ))
        elif not any(item.type == "pivot" for item in changes):
            changes.append(LogicChange(
                "refinement", old_snapshot.content[:80], new_snapshot.content[:80], 0.0
            ))

    unique: dict[tuple[str, str, str], LogicChange] = {}
    for item in changes:
        unique.setdefault((item.type, item.old_concept, item.new_concept), item)
    return list(unique.values())


def render_evolution_svg(chain: list[Snapshot]) -> str:
    """Render a minimal, XML-escaped SVG timeline."""
    width = max(320, 180 * max(1, len(chain)))
    height = 180
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="{}" height="{}" viewBox="0 0 {} {}">'.format(
            width, height, width, height
        ),
        '<line x1="40" y1="70" x2="{}" y2="70" stroke="#888" stroke-width="2"/>'.format(width - 40),
    ]
    colors = {
        "breakthrough": "#1b8f55",
        "frustration": "#b34b4b",
        "uncertainty": "#b28a25",
        "confidence": "#3572b8",
    }
    for index, snapshot in enumerate(chain):
        x = 50 + index * 160
        emotion = sorted(snapshot.emotional_markers)[0] if snapshot.emotional_markers else ""
        color = colors.get(emotion, "#777777")
        label = html.escape(snapshot.content[:22])
        parts.append('<circle cx="{}" cy="70" r="12" fill="{}"/>'.format(x, color))
        parts.append('<text x="{}" y="104" font-size="11" text-anchor="middle">{}</text>'.format(x, label))
        parts.append('<text x="{}" y="124" font-size="9" text-anchor="middle">v{}</text>'.format(x, snapshot.version))
    parts.append("</svg>")
    return "".join(parts)
