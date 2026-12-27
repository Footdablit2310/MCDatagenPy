"""Typed client asset builders for Minecraft 1.21.1.

These builders cover the stable structure of block and item models.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Sequence


def _triple(value: Sequence[float], label: str) -> tuple[float, float, float]:
    if isinstance(value, (str, bytes)) or len(value) != 3:
        raise ValueError(f"{label} must contain exactly three numbers.")
    if any(not isinstance(part, (int, float)) or isinstance(part, bool) for part in value):
        raise TypeError(f"{label} values must be numbers.")
    return (value[0], value[1], value[2])


@dataclass(frozen=True, slots=True)
class ModelFace:
    """One face in a block model element."""

    texture: str
    uv: Sequence[float] | None = None
    cullface: str | None = None
    rotation: int | None = None
    tintindex: int | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.texture, str) or not self.texture:
            raise ValueError("A model face needs a texture reference.")
        if self.uv is not None:
            if len(self.uv) != 4 or any(not isinstance(v, (int, float)) or isinstance(v, bool) for v in self.uv):
                raise ValueError("Face UV must contain four numbers.")
        if self.cullface is not None and self.cullface not in {"down", "up", "north", "south", "west", "east"}:
            raise ValueError("Face cullface must be a valid direction.")
        if self.rotation is not None and self.rotation not in (0, 90, 180, 270):
            raise ValueError("Face rotation must be 0, 90, 180, or 270.")
        if self.tintindex is not None and (not isinstance(self.tintindex, int) or isinstance(self.tintindex, bool)):
            raise TypeError("Face tintindex must be an integer.")

    def to_json(self) -> dict[str, Any]:
        result: dict[str, Any] = {"texture": self.texture}
        if self.uv is not None:
            result["uv"] = list(self.uv)
        if self.cullface is not None:
            result["cullface"] = self.cullface
        if self.rotation is not None:
            result["rotation"] = self.rotation
        if self.tintindex is not None:
            result["tintindex"] = self.tintindex
        return result


@dataclass(frozen=True, slots=True)
class ModelElement:
    """A cuboid element in a block model."""

    from_: Sequence[float]
    to: Sequence[float]
    faces: Mapping[str, ModelFace | Mapping[str, Any]]
    rotation: Mapping[str, Any] | None = None
    shade: bool | None = None
    light_emission: int | None = None

    def __post_init__(self) -> None:
        start = _triple(self.from_, "Element from")
        end = _triple(self.to, "Element to")
        if any(v < -16 or v > 32 for v in (*start, *end)):
            raise ValueError("Element coordinates must be between -16 and 32.")
        if not self.faces:
            raise ValueError("A model element needs at least one face.")
        if any(side not in {"down", "up", "north", "south", "west", "east"} for side in self.faces):
            raise ValueError("Model element face names must be down, up, north, south, west, or east.")
        if self.rotation is not None:
            required = {"origin", "axis", "angle"}
            if not required.issubset(self.rotation):
                raise ValueError("Element rotation requires origin, axis, and angle.")
            _triple(self.rotation["origin"], "Element rotation origin")
            if self.rotation["axis"] not in {"x", "y", "z"}:
                raise ValueError("Element rotation axis must be x, y, or z.")
            if self.rotation["angle"] not in {-45, -22.5, 0, 22.5, 45}:
                raise ValueError("Minecraft 1.21.1 element rotation angle must be -45, -22.5, 0, 22.5, or 45.")
            if "rescale" in self.rotation and not isinstance(self.rotation["rescale"], bool):
                raise TypeError("Element rotation rescale must be a boolean.")
        if self.shade is not None and not isinstance(self.shade, bool):
            raise TypeError("Element shade must be a boolean.")
        if self.light_emission is not None and (
            not isinstance(self.light_emission, int) or isinstance(self.light_emission, bool)
            or not 0 <= self.light_emission <= 15
        ):
            raise ValueError("Element light_emission must be an integer from 0 to 15.")

    def to_json(self) -> dict[str, Any]:
        faces = {
            side: face.to_json() if isinstance(face, ModelFace) else dict(face)
            for side, face in self.faces.items()
        }
        result: dict[str, Any] = {"from": list(self.from_), "to": list(self.to), "faces": faces}
        if self.rotation is not None:
            result["rotation"] = dict(self.rotation)
        if self.shade is not None:
            result["shade"] = self.shade
        if self.light_emission is not None:
            result["light_emission"] = self.light_emission
        return result


@dataclass(frozen=True, slots=True)
class Model:
    """A block or item model JSON document."""

    parent: str | None = None
    textures: Mapping[str, str] | None = None
    elements: Sequence[ModelElement | Mapping[str, Any]] | None = None
    display: Mapping[str, Any] | None = None
    overrides: Sequence[Mapping[str, Any]] | None = None
    ambientocclusion: bool | None = None
    gui_light: str | None = None

    def __post_init__(self) -> None:
        if self.parent is not None and (not isinstance(self.parent, str) or not self.parent):
            raise ValueError("Model parent must be a non-empty resource location.")
        if self.gui_light is not None and self.gui_light not in {"front", "side"}:
            raise ValueError("gui_light must be 'front' or 'side'.")

    def to_json(self) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key in ("parent", "textures", "display", "overrides", "ambientocclusion", "gui_light"):
            value = getattr(self, key)
            if value is not None:
                result[key] = dict(value) if isinstance(value, Mapping) else list(value) if key == "overrides" else value
        if self.elements is not None:
            result["elements"] = [
                element.to_json() if isinstance(element, ModelElement) else dict(element)
                for element in self.elements
            ]
        return result

