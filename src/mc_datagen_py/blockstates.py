"""Manual Minecraft 1.21.1 blockstate variant builders.

Only the variants format is generated. Multipart blockstates are deliberately
not represented by this API.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Sequence


@dataclass(frozen=True, slots=True)
class BlockStateVariant:
    """One model application inside a blockstate variant."""

    model: str
    x: int = 0
    y: int = 0
    uvlock: bool = False
    weight: int = 1

    def __post_init__(self) -> None:
        if not isinstance(self.model, str) or not self.model:
            raise ValueError("Blockstate model must be a non-empty resource location.")
        if isinstance(self.x, bool) or self.x not in (0, 90, 180, 270):
            raise ValueError("Blockstate x rotation must be 0, 90, 180, or 270.")
        if isinstance(self.y, bool) or self.y not in (0, 90, 180, 270):
            raise ValueError("Blockstate y rotation must be 0, 90, 180, or 270.")
        if not isinstance(self.uvlock, bool):
            raise TypeError("Blockstate uvlock must be a boolean.")
        if not isinstance(self.weight, int) or isinstance(self.weight, bool) or self.weight < 1:
            raise ValueError("Blockstate weight must be a positive integer.")

    def to_json(self) -> dict[str, Any]:
        result: dict[str, Any] = {"model": self.model}
        if self.x:
            result["x"] = self.x
        if self.y:
            result["y"] = self.y
        if self.uvlock:
            result["uvlock"] = True
        if self.weight != 1:
            result["weight"] = self.weight
        return result


BlockStateApplication = BlockStateVariant | Mapping[str, Any]


def _serialize_application(value: Any) -> dict[str, Any] | list[dict[str, Any]]:
    if isinstance(value, BlockStateVariant):
        return value.to_json()
    if isinstance(value, Mapping):
        return dict(value)
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes)):
        if not value:
            raise ValueError("A weighted blockstate variant must not be empty.")
        if not all(isinstance(item, (BlockStateVariant, Mapping)) for item in value):
            raise TypeError("Blockstate variant arrays must contain model application objects.")
        return [item.to_json() if isinstance(item, BlockStateVariant) else dict(item) for item in value]
    raise TypeError("Each blockstate variant must be an application object or a non-empty array.")


@dataclass(frozen=True, slots=True)
class BlockState:
    """A manually specified blockstate JSON document using variants only.

    Variant keys are copied verbatim, including the empty default key and
    comma-separated property combinations. Values may be one application,
    a weighted array, or raw mappings for less common fields.
    """

    variants: Mapping[str, BlockStateApplication | Sequence[BlockStateApplication]]

    def __post_init__(self) -> None:
        if not isinstance(self.variants, Mapping):
            raise TypeError("BlockState.variants must be a mapping.")
        if not self.variants:
            raise ValueError("A blockstate must define at least one variant.")
        if any(not isinstance(key, str) for key in self.variants):
            raise TypeError("Blockstate variant keys must be strings.")
        for value in self.variants.values():
            _serialize_application(value)

    def to_json(self) -> dict[str, Any]:
        return {"variants": {key: _serialize_application(value) for key, value in self.variants.items()}}
