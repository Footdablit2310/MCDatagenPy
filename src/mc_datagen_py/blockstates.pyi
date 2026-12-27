"""Typed builders for manual Minecraft 1.21.1 blockstate variants.

This module deliberately models the ``variants`` form only. Multipart
blockstates and automatic property/state expansion are outside the API.
"""
from typing import Any, Mapping, Sequence

class BlockStateVariant:
    """One model application for a blockstate variant.

    Rotations are restricted to quarter turns. Default-valued options are
    omitted from the serialized JSON representation.
    """

    model: str
    x: int
    y: int
    uvlock: bool
    weight: int

    def __init__(
        self,
        model: str,
        x: int = ...,
        y: int = ...,
        uvlock: bool = ...,
        weight: int = ...,
    ) -> None: ...
    def to_json(self) -> dict[str, Any]: ...

BlockStateApplication = BlockStateVariant | Mapping[str, Any]
BlockStateApplications = Sequence[BlockStateApplication]

class BlockState:
    """An explicit, non-empty mapping of variant keys to model applications.

    Keys are copied verbatim. Values may be one application or a non-empty
    sequence of weighted alternatives. Raw mappings are accepted as an
    escape hatch for additional application fields.
    """

    variants: Mapping[str, BlockStateApplication | BlockStateApplications]

    def __init__(
        self,
        variants: Mapping[str, BlockStateApplication | BlockStateApplications],
    ) -> None: ...
    def to_json(self) -> dict[str, Any]: ...
