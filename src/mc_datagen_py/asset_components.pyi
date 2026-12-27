from typing import Any, Mapping, Sequence

class ModelFace:
    texture: str
    uv: Sequence[float] | None
    cullface: str | None
    rotation: int | None
    tintindex: int | None
    def __init__(self, texture: str, uv: Sequence[float] | None = ..., cullface: str | None = ..., rotation: int | None = ..., tintindex: int | None = ...) -> None: ...
    def __post_init__(self) -> None: ...
    def to_json(self) -> dict[str, Any]: ...

class ModelElement:
    from_: Sequence[float]
    to: Sequence[float]
    faces: Mapping[str, ModelFace | Mapping[str, Any]]
    rotation: Mapping[str, Any] | None
    shade: bool | None
    light_emission: int | None
    def __init__(self, from_: Sequence[float], to: Sequence[float], faces: Mapping[str, ModelFace | Mapping[str, Any]], rotation: Mapping[str, Any] | None = ..., shade: bool | None = ..., light_emission: int | None = ...) -> None: ...
    def __post_init__(self) -> None: ...
    def to_json(self) -> dict[str, Any]: ...

class Model:
    parent: str | None
    textures: Mapping[str, str] | None
    elements: Sequence[ModelElement | Mapping[str, Any]] | None
    display: Mapping[str, Any] | None
    overrides: Sequence[Mapping[str, Any]] | None
    ambientocclusion: bool | None
    gui_light: str | None
    def __init__(self, parent: str | None = ..., textures: Mapping[str, str] | None = ..., elements: Sequence[ModelElement | Mapping[str, Any]] | None = ..., display: Mapping[str, Any] | None = ..., overrides: Sequence[Mapping[str, Any]] | None = ..., ambientocclusion: bool | None = ..., gui_light: str | None = ...) -> None: ...
    def __post_init__(self) -> None: ...
    def to_json(self) -> dict[str, Any]: ...

class BlockState:
    variants: Mapping[str, Any] | None
    multipart: Sequence[Mapping[str, Any]] | None
    def __init__(self, variants: Mapping[str, Any] | None = ..., multipart: Sequence[Mapping[str, Any]] | None = ...) -> None: ...
    def __post_init__(self) -> None: ...
    def to_json(self) -> dict[str, Any]: ...
