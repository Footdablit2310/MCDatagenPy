"""Typed advancement builders for vanilla Minecraft 1.21.1."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

from .recipes import ItemStack
from .advancement_components import AdvancementCriterion, AdvancementRewards, AdvancementTrigger


@dataclass(frozen=True, slots=True)
class AdvancementDisplay:
    """The optional display section of an advancement."""

    icon: ItemStack
    title: str | Mapping[str, Any]
    description: str | Mapping[str, Any]
    frame: str = "task"
    background: str | None = None
    show_toast: bool = True
    announce_to_chat: bool = True
    hidden: bool = False

    def __post_init__(self) -> None:
        if self.frame not in {"task", "challenge", "goal"}:
            raise ValueError(f"Invalid advancement frame: {self.frame!r}")
        if self.background is not None:
            value = self.background
            if not isinstance(value, str) or not value:
                raise ValueError("Advancement background must be a resource identifier.")

    def to_json(self) -> dict[str, Any]:
        data: dict[str, Any] = {
            "icon": self.icon.to_json(),
            "title": self.title,
            "description": self.description,
            "frame": self.frame,
            "show_toast": self.show_toast,
            "announce_to_chat": self.announce_to_chat,
            "hidden": self.hidden,
        }
        if self.background is not None:
            data["background"] = self.background
        return data


@dataclass(frozen=True, slots=True)
class Advancement:
    """A complete advancement; trigger conditions remain vanilla JSON objects."""

    criteria: Mapping[str, AdvancementCriterion | Mapping[str, Any]]
    parent: str | None = None
    display: AdvancementDisplay | None = None
    requirements: tuple[tuple[str, ...], ...] | None = None
    rewards: AdvancementRewards | Mapping[str, Any] | None = None
    sends_telemetry_event: bool | None = None

    def __post_init__(self) -> None:
        if not self.criteria:
            raise ValueError("An advancement must define at least one criterion.")
        if any(not name for name in self.criteria):
            raise ValueError("Advancement criterion names cannot be empty.")
        if self.parent is not None:
            value = self.parent
            if not isinstance(value, str) or not value or value.count(":") > 1:
                raise ValueError(f"Invalid advancement parent: {value!r}")
        if self.requirements is not None:
            known = set(self.criteria)
            if not self.requirements or any(not group for group in self.requirements):
                raise ValueError("Advancement requirements must contain non-empty groups.")
            unknown = {name for group in self.requirements for name in group} - known
            if unknown:
                raise ValueError(f"Requirements reference unknown criteria: {sorted(unknown)}")

    def to_json(self) -> dict[str, Any]:
        data: dict[str, Any] = {"criteria": {name: (value.to_json() if isinstance(value, AdvancementCriterion) else dict(value)) for name, value in self.criteria.items()}}
        if self.parent is not None:
            data["parent"] = self.parent
        if self.display is not None:
            data["display"] = self.display.to_json()
        if self.requirements is not None:
            data["requirements"] = [list(group) for group in self.requirements]
        if self.rewards is not None:
            data["rewards"] = self.rewards.to_json() if isinstance(self.rewards, AdvancementRewards) else dict(self.rewards)
        if self.sends_telemetry_event is not None:
            data["sends_telemetry_event"] = self.sends_telemetry_event
        return data
