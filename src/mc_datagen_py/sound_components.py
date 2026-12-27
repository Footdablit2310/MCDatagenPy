"""Typed builders for Minecraft sound definitions (sounds.json)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Sequence


@dataclass(frozen=True, slots=True)
class SoundEntry:
    """A sound file or another sound event referenced by a sound event."""

    name: str
    type: str = "file"
    volume: float | None = None
    pitch: float | None = None
    weight: int | None = None
    stream: bool | None = None
    preload: bool | None = None
    attenuation_distance: int | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name:
            raise ValueError("Sound entry name must be a non-empty resource location.")
        if self.type not in ("file", "event"):
            raise ValueError("Sound entry type must be 'file' or 'event'.")
        for field_name in ("volume", "pitch"):
            value = getattr(self, field_name)
            if value is not None and (
                not isinstance(value, (int, float)) or isinstance(value, bool) or value <= 0
            ):
                raise ValueError(f"Sound entry {field_name} must be a positive number.")
        if self.weight is not None and (
            not isinstance(self.weight, int) or isinstance(self.weight, bool) or not 1 <= self.weight <= 2_147_483_647
        ):
            raise ValueError("Sound entry weight must be a positive integer.")
        for field_name in ("stream", "preload"):
            value = getattr(self, field_name)
            if value is not None and not isinstance(value, bool):
                raise TypeError(f"Sound entry {field_name} must be a boolean.")
        if self.attenuation_distance is not None and (
            not isinstance(self.attenuation_distance, int)
            or isinstance(self.attenuation_distance, bool)
            or not 1 <= self.attenuation_distance <= 2_147_483_647
        ):
            raise ValueError("Sound entry attenuation_distance must be an integer from 1 to 2147483647.")

    @classmethod
    def file(
        cls, name: str, *, volume: float | None = None, pitch: float | None = None,
        weight: int | None = None, stream: bool | None = None,
        preload: bool | None = None, attenuation_distance: int | None = None,
    ) -> SoundEntry:
        """Create a file-backed sound entry."""
        return cls(name, "file", volume, pitch, weight, stream, preload, attenuation_distance)

    @classmethod
    def event(
        cls, name: str, *, volume: float | None = None, pitch: float | None = None,
        weight: int | None = None, stream: bool | None = None,
        preload: bool | None = None, attenuation_distance: int | None = None,
    ) -> SoundEntry:
        """Create an entry that references another sound event."""
        return cls(name, "event", volume, pitch, weight, stream, preload, attenuation_distance)

    def to_json(self) -> str | dict[str, Any]:
        values: dict[str, Any] = {"name": self.name}
        if self.type != "file":
            values["type"] = self.type
        for key in ("volume", "pitch", "weight", "stream", "preload", "attenuation_distance"):
            value = getattr(self, key)
            if value is not None:
                values[key] = value
        if self.type == "file" and len(values) == 1:
            return self.name
        return values


@dataclass(frozen=True, slots=True)
class SoundEvent:
    """One named event in sounds.json."""

    sounds: Sequence[SoundEntry | str]
    subtitle: str | None = None
    replace: bool | None = None

    def __post_init__(self) -> None:
        if not self.sounds:
            raise ValueError("A sound event needs at least one sound entry.")
        if any(not isinstance(entry, (SoundEntry, str)) for entry in self.sounds):
            raise TypeError("Sound event entries must be SoundEntry objects or strings.")
        if any(isinstance(entry, str) and not entry for entry in self.sounds):
            raise ValueError("Sound event string entries must not be empty.")
        if self.subtitle is not None and (not isinstance(self.subtitle, str) or not self.subtitle):
            raise ValueError("Sound event subtitle must be a non-empty translation key.")
        if self.replace is not None and not isinstance(self.replace, bool):
            raise TypeError("Sound event replace must be a boolean.")

    def to_json(self) -> dict[str, Any]:
        result: dict[str, Any] = {
            "sounds": [
                entry.to_json() if isinstance(entry, SoundEntry) else entry
                for entry in self.sounds
            ]
        }
        if self.subtitle is not None:
            result["subtitle"] = self.subtitle
        if self.replace is not None:
            result["replace"] = self.replace
        return result


@dataclass(frozen=True, slots=True)
class SoundDefinitions:
    """A complete sounds.json mapping."""

    events: Mapping[str, SoundEvent | Mapping[str, Any]]

    def __post_init__(self) -> None:
        if not self.events:
            raise ValueError("Sound definitions must contain at least one event.")
        for name, event in self.events.items():
            if not isinstance(name, str) or not name or ":" in name:
                raise ValueError("Sound event names must be non-empty, unqualified names; the namespace comes from sounds.json.")
            if not isinstance(event, (SoundEvent, Mapping)):
                raise TypeError("Sound event definitions must be SoundEvent objects or mappings.")

    def to_json(self) -> dict[str, Any]:
        return {
            name: event.to_json() if isinstance(event, SoundEvent) else dict(event)
            for name, event in self.events.items()
        }
