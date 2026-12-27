"""Typed world-generation builders for vanilla Minecraft 1.21.1.

The builders validate the stable outer shape of common worldgen resources while
leaving versioned codec-specific payloads as ordinary mappings.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Sequence

from .identifiers import Identifier


def _mapping(value: Mapping[str, Any], label: str) -> dict[str, Any]:
    if not isinstance(value, Mapping):
        raise TypeError(f"{label} must be a mapping.")
    return dict(value)


def _identifier(value: str, label: str) -> str:
    try:
        return str(Identifier.parse(value))
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{label} must be a valid resource identifier.") from exc


@dataclass(frozen=True, slots=True)
class ConfiguredFeature:
    """A configured feature: a feature codec type and its configuration."""

    type: str
    config: Mapping[str, Any]

    def __post_init__(self) -> None:
        _identifier(self.type, "Feature type")
        _mapping(self.config, "Feature config")

    def to_json(self) -> dict[str, Any]:
        return {"type": self.type, "config": dict(self.config)}


@dataclass(frozen=True, slots=True)
class ConfiguredCarver:
    """A configured carver: a carver codec type and its configuration."""

    type: str
    config: Mapping[str, Any]

    def __post_init__(self) -> None:
        _identifier(self.type, "Carver type")
        _mapping(self.config, "Carver config")

    def to_json(self) -> dict[str, Any]:
        return {"type": self.type, "config": dict(self.config)}


@dataclass(frozen=True, slots=True)
class PlacedFeature:
    """A placed feature referencing a configured feature and placement modifiers."""

    feature: str
    placement: Sequence[Mapping[str, Any]]

    def __post_init__(self) -> None:
        _identifier(self.feature, "Placed feature reference")
        if not isinstance(self.placement, Sequence) or isinstance(self.placement, (str, bytes)):
            raise TypeError("Placement modifiers must be a sequence of mappings.")
        if any(not isinstance(value, Mapping) for value in self.placement):
            raise TypeError("Every placement modifier must be a mapping.")

    def to_json(self) -> dict[str, Any]:
        return {"feature": self.feature, "placement": [dict(value) for value in self.placement]}


@dataclass(frozen=True, slots=True)
class Biome:
    """A biome's stable outer structure; codec payloads remain extensible mappings."""

    data: Mapping[str, Any]

    def __post_init__(self) -> None:
        payload = _mapping(self.data, "Biome data")
        required = {"has_precipitation", "temperature", "downfall", "effects",
                    "spawners", "spawn_costs", "carvers", "features"}
        missing = required - payload.keys()
        if missing:
            raise ValueError(f"Biome is missing required fields: {sorted(missing)}")
        if not isinstance(payload["effects"], Mapping):
            raise TypeError("Biome effects must be a mapping.")
        for field in ("spawners", "spawn_costs", "carvers", "features"):
            if not isinstance(payload[field], (Mapping, list, tuple)):
                raise TypeError(f"Biome {field} must be a mapping or sequence.")

    def to_json(self) -> dict[str, Any]:
        return dict(self.data)


@dataclass(frozen=True, slots=True)
class Structure:
    """A structure definition with a structure codec type and remaining settings."""

    type: str
    settings: Mapping[str, Any]

    def __post_init__(self) -> None:
        _identifier(self.type, "Structure type")
        settings = _mapping(self.settings, "Structure settings")
        if "type" in settings:
            raise ValueError("Structure settings must not override the structure type.")

    def to_json(self) -> dict[str, Any]:
        return {"type": self.type, **dict(self.settings)}


@dataclass(frozen=True, slots=True)
class StructureSet:
    """A structure set containing weighted structure references and placement data."""

    structures: Sequence[Mapping[str, Any]]
    placement: Mapping[str, Any]

    def __post_init__(self) -> None:
        if not self.structures:
            raise ValueError("A structure set must contain at least one structure.")
        for entry in self.structures:
            if not isinstance(entry, Mapping) or "structure" not in entry or "weight" not in entry:
                raise ValueError("Each structure set entry needs structure and weight.")
            _identifier(entry["structure"], "Structure reference")
            if not isinstance(entry["weight"], int) or isinstance(entry["weight"], bool) or entry["weight"] < 1:
                raise ValueError("Structure weights must be positive integers.")
        _mapping(self.placement, "Structure placement")

    def to_json(self) -> dict[str, Any]:
        return {"structures": [dict(value) for value in self.structures],
                "placement": dict(self.placement)}


@dataclass(frozen=True, slots=True)
class NoiseSettings:
    """A noise-settings registry entry; all versioned fields are preserved verbatim."""

    data: Mapping[str, Any]

    def __post_init__(self) -> None:
        _mapping(self.data, "Noise settings")

    def to_json(self) -> dict[str, Any]:
        return dict(self.data)
