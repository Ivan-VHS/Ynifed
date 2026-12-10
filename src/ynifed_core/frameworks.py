"""Contract-first framework planning for Ynifed.

A framework may declare what it needs and provides, but this planner never
executes handlers or grants host privileges. Execution remains a separate,
explicitly reviewed integration boundary.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import re
from typing import Iterable, Sequence

_ID = re.compile(r"^[a-z][a-z0-9]*(?:[._-][a-z0-9]+)*$")
_VERSION = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")

# These effects are intentionally plan-only; host actions require another API.
_FORBIDDEN_EFFECTS = frozenset({
    "process.spawn", "network.write", "filesystem.write",
    "hardware.write", "identity.mutate", "privilege.escalate",
})


class FrameworkError(ValueError):
    """Invalid framework contract or unsafe composition request."""


@dataclass(frozen=True)
class FrameworkContract:
    framework_id: str
    version: str
    domain: str
    dependencies: tuple[str, ...] = ()
    provides: tuple[str, ...] = ()
    requires: tuple[str, ...] = ()
    effects: tuple[str, ...] = ("analysis.read", "plan.emit")


@dataclass(frozen=True)
class FrameworkPlan:
    ordered_ids: tuple[str, ...]
    granted_capabilities: tuple[str, ...]
    effects: tuple[str, ...]
    executable: bool = False


def validate_catalog(items: Iterable[FrameworkContract]) -> dict[str, FrameworkContract]:
    contracts = tuple(items)
    if not contracts:
        raise FrameworkError("framework catalog cannot be empty")
    catalog: dict[str, FrameworkContract] = {}
    for item in contracts:
        if not isinstance(item, FrameworkContract):
            raise FrameworkError("all entries must be FrameworkContract values")
        if not _ID.fullmatch(item.framework_id) or not _VERSION.fullmatch(item.version):
            raise FrameworkError(f"invalid framework identity/version: {item.framework_id!r}")
        if not item.domain.strip():
            raise FrameworkError(f"{item.framework_id}: domain is required")
        if item.framework_id in catalog:
            raise FrameworkError(f"duplicate framework id: {item.framework_id}")
        for label, values in (
            ("dependencies", item.dependencies), ("provides", item.provides),
            ("requires", item.requires), ("effects", item.effects),
        ):
            if len(values) != len(set(values)) or any(not _ID.fullmatch(v) for v in values):
                raise FrameworkError(f"{item.framework_id}: malformed {label}")
        if _FORBIDDEN_EFFECTS.intersection(item.effects):
            raise FrameworkError(f"{item.framework_id}: forbidden effect declared")
        catalog[item.framework_id] = item

    for item in contracts:
        for dependency in item.dependencies:
            if dependency not in catalog or dependency == item.framework_id:
                raise FrameworkError(f"{item.framework_id}: invalid dependency {dependency}")
    _resolve(catalog, tuple(catalog))
    return catalog


def _resolve(catalog: dict[str, FrameworkContract],
             selected: Sequence[str]) -> tuple[str, ...]:
    closure: set[str] = set()

    def include(key: str) -> None:
        if key not in catalog:
            raise FrameworkError(f"unknown framework: {key}")
        if key in closure:
            return
        closure.add(key)
        for dependency in catalog[key].dependencies:
            include(dependency)

    for key in selected:
        include(key)

    states: dict[str, int] = {}
    ordered: list[str] = []

    def visit(key: str) -> None:
        status = states.get(key, 0)
        if status == 1:
            raise FrameworkError(f"dependency cycle at {key}")
        if status == 2:
            return
        states[key] = 1
        for dependency in catalog[key].dependencies:
            visit(dependency)
        states[key] = 2
        ordered.append(key)

    for key in catalog:
        if key in closure:
            visit(key)
    return tuple(ordered)


def plan_frameworks(
    items: Iterable[FrameworkContract],
    selected: Sequence[str],
    *,
    initial_capabilities: Iterable[str] = (),
    allow_effects: Iterable[str] = ("analysis.read", "plan.emit"),
) -> FrameworkPlan:
    catalog = validate_catalog(items)
    ordered = _resolve(catalog, selected)
    available = set(initial_capabilities)
    permitted = set(allow_effects)
    observed_effects: set[str] = set()

    for framework_id in ordered:
        item = catalog[framework_id]
        missing = set(item.requires).difference(available)
        if missing:
            raise FrameworkError(
                f"{framework_id}: missing capabilities {', '.join(sorted(missing))}"
            )
        denied = set(item.effects).difference(permitted)
        if denied or _FORBIDDEN_EFFECTS.intersection(item.effects):
            raise FrameworkError(
                f"{framework_id}: effects require a separate trusted adapter: "
                f"{', '.join(sorted(denied or _FORBIDDEN_EFFECTS.intersection(item.effects)))}"
            )
        available.update(item.provides)
        observed_effects.update(item.effects)

    return FrameworkPlan(
        ordered_ids=ordered,
        granted_capabilities=tuple(sorted(available)),
        effects=tuple(sorted(observed_effects)),
        executable=False,
    )


@dataclass
class EvidenceLedger:
    """Three independent evidence channels: implementation, tests and contracts."""
    implementation_refs: set[str] = field(default_factory=set)
    test_refs: set[str] = field(default_factory=set)
    contract_refs: set[str] = field(default_factory=set)

    def add(self, channel: str, reference: str) -> None:
        if not reference or not reference.strip():
            raise FrameworkError("evidence reference cannot be empty")
        target = {
            "implementation": self.implementation_refs,
            "tests": self.test_refs,
            "contracts": self.contract_refs,
        }.get(channel)
        if target is None:
            raise FrameworkError(f"unknown evidence channel: {channel}")
        target.add(reference.strip())

    @property
    def review_ready(self) -> bool:
        return bool(self.implementation_refs and self.test_refs and self.contract_refs)
