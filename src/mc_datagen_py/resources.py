"""Core resource abstractions for Minecraft datapacks and resource packs."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any, Mapping

from .identifiers import Identifier


@dataclass(frozen=True, slots=True)
class Resource:
    """A JSON resource and its output location relative to a pack root."""

    path: Path
    data: Mapping[str, Any]

    def __post_init__(self) -> None:
        if self.path.is_absolute() or ".." in self.path.parts:
            raise ValueError(f"Resource path must stay inside the pack: {self.path}")
        if self.path.suffix != ".json":
            raise ValueError("JSON resources must use the .json extension.")

    def render(self, *, indent: int = 4) -> str:
        return json.dumps(self.data, ensure_ascii=False, indent=indent) + "\n"

    def write(self, pack_root: Path, *, indent: int = 4) -> Path:
        destination = pack_root / self.path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(self.render(indent=indent), encoding="utf-8")
        return destination


def data_resource(
    identifier: Identifier | str,
    registry: str,
    data: Mapping[str, Any],
    *,
    default_namespace: str,
) -> Resource:
    """Create a resource under data/<namespace>/<registry>/<path>.json."""
    key = identifier if isinstance(identifier, Identifier) else Identifier.parse(
        identifier, default_namespace=default_namespace
    )
    if not registry or registry.startswith("/") or ".." in registry.split("/"):
        raise ValueError(f"Invalid resource registry path: {registry!r}")
    return Resource(Path("data") / key.namespace / registry / f"{key.path}.json", data)


def asset_resource(
    identifier: Identifier | str,
    category: str,
    data: Mapping[str, Any],
    *,
    default_namespace: str,
) -> Resource:
    """Create a resource under assets/<namespace>/<category>/<path>.json."""
    key = identifier if isinstance(identifier, Identifier) else Identifier.parse(
        identifier, default_namespace=default_namespace
    )
    if not category or category.startswith("/") or ".." in category.split("/"):
        raise ValueError(f"Invalid asset category: {category!r}")
    return Resource(Path("assets") / key.namespace / category / f"{key.path}.json", data)
