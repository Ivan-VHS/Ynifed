"""Reaper effect-manifest validation for Ynifed (Unified).

Ynifed validates Reaper integration metadata before a work item is admitted. It
never executes a Reaper program and treats external effects as denied unless
both the repository policy and task manifest grant them.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Mapping

CONTRACT = "reaper.platform-runtime/v1"
_ALLOWED_EFFECTS = {
    "clock", "filesystem.read", "system.info", "telemetry", "profiling"
}
_EFFECT_TO_OPS = {
    "clock": {"clock.monotonic", "clock.rtc.read"},
    "filesystem.read": {"filesystem.open_read", "filesystem.read"},
    "system.info": {"system.config_read", "device.enumerate", "driver.query"},
    "telemetry": {"runtime.telemetry_emit"},
    "profiling": {"runtime.profile_mark"},
}


class ReaperManifestError(ValueError):
    """A Reaper integration manifest violates the Ynifed policy."""


@dataclass(frozen=True)
class ValidatedReaperManifest:
    module: str
    effects: frozenset[str]
    operations: frozenset[str]
    source: Path


def validate_reaper_manifest(
    document: Mapping[str, object],
    source: str | Path,
    granted_effects: Iterable[str] = _ALLOWED_EFFECTS,
) -> ValidatedReaperManifest:
    if document.get("contract") != CONTRACT:
        raise ReaperManifestError("unsupported Reaper platform contract")
    module = document.get("module")
    effects_value = document.get("effects")
    if not isinstance(module, str) or not module.strip():
        raise ReaperManifestError("module must be a non-empty string")
    if not isinstance(effects_value, list) or not all(isinstance(item, str) for item in effects_value):
        raise ReaperManifestError("effects must be a list of strings")
    effects = frozenset(effects_value)
    unknown = effects - _ALLOWED_EFFECTS
    denied = effects - frozenset(granted_effects)
    if unknown:
        raise ReaperManifestError(f"unknown effects: {', '.join(sorted(unknown))}")
    if denied:
        raise ReaperManifestError(f"effects not granted by Ynifed: {', '.join(sorted(denied))}")
    operations: set[str] = set()
    for effect in effects:
        operations.update(_EFFECT_TO_OPS[effect])
    return ValidatedReaperManifest(
        module=module, effects=effects, operations=frozenset(operations), source=Path(source)
    )


def resolve_workspace_read(workspace: str | Path, candidate: str | Path) -> Path:
    root = Path(workspace).resolve()
    target = (root / candidate).resolve()
    try:
        target.relative_to(root)
    except ValueError as error:
        raise ReaperManifestError("Reaper source path escapes the Ynifed workspace") from error
    if target.suffix != ".rpr":
        raise ReaperManifestError("only .rpr source files are accepted by this read-only bridge")
    return target
