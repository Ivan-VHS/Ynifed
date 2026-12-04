"""Explicit, deterministic snapshot-to-diff pact checks."""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from typing import Mapping

from .domain import Snapshot, ValidationError


@dataclass(frozen=True, slots=True)
class PactViolation:
    severity: str
    message: str
    snapshot_id: str
    code_diff_line: int = -1

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def _required_concepts(snapshot: Snapshot) -> tuple[str, ...]:
    raw = snapshot.metadata.get("required_concepts", "")
    if not raw:
        return ()
    try:
        values = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValidationError("metadata.required_concepts must be a JSON array") from exc
    if not isinstance(values, list) or any(not isinstance(item, str) or not item.strip() for item in values):
        raise ValidationError("metadata.required_concepts must be a JSON array of non-empty strings")
    return tuple(dict.fromkeys(item.strip() for item in values))


def verify_pact_implementation(
    snapshot: Snapshot,
    diff: str,
    declared_deviations: Mapping[str, str] | None = None,
) -> list[PactViolation]:
    """Check explicit criteria in a unified diff; no semantic inference is claimed."""
    if not isinstance(diff, str) or not diff.strip():
        raise ValidationError("diff must be non-empty text")
    deviations = declared_deviations or {}
    if not isinstance(deviations, Mapping):
        raise ValidationError("declared_deviations must be a mapping")

    concepts = _required_concepts(snapshot)
    if not concepts:
        return [PactViolation(
            "warning",
            "Snapshot has no explicit required_concepts; pact verification is advisory only",
            snapshot.snapshot_id,
        )]

    lines = diff.splitlines()
    lowered = [line.casefold() for line in lines]
    violations: list[PactViolation] = []
    for concept in concepts:
        line_number = next(
            (index for index, line in enumerate(lowered, 1) if concept.casefold() in line),
            -1,
        )
        if line_number >= 0:
            continue
        reason = deviations.get(concept, "").strip()
        if reason:
            severity = "warning"
            message = "Required concept {!r} is absent; declared deviation: {}".format(concept, reason)
        else:
            severity = "critical"
            message = "Required concept {!r} is absent and has no declared deviation".format(concept)
        violations.append(PactViolation(severity, message, snapshot.snapshot_id, -1))
    return violations
