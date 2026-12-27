"""Minecraft resource identifiers."""

from __future__ import annotations

from dataclasses import dataclass
import re

_NAMESPACE_PATTERN = re.compile(r"^[a-z0-9_.-]+$")
_PATH_PATTERN = re.compile(r"^[a-z0-9/._-]+$")


@dataclass(frozen=True, slots=True)
class Identifier:
    """A validated Minecraft namespaced identifier."""

    namespace: str
    path: str

    def __post_init__(self) -> None:
        if not _NAMESPACE_PATTERN.fullmatch(self.namespace):
            raise ValueError(f"Invalid Minecraft namespace: {self.namespace!r}")
        if not _PATH_PATTERN.fullmatch(self.path):
            raise ValueError(f"Invalid Minecraft resource path: {self.path!r}")
        if self.path.startswith("/") or self.path.endswith("/") or "//" in self.path:
            raise ValueError(f"Invalid Minecraft resource path: {self.path!r}")
        if any(part in {".", ".."} for part in self.path.split("/")):
            raise ValueError(f"Invalid Minecraft resource path: {self.path!r}")

    @classmethod
    def parse(cls, value: str, *, default_namespace: str = "minecraft") -> Identifier:
        """Parse 'namespace:path', defaulting to the supplied namespace."""
        if not isinstance(value, str) or not value:
            raise ValueError("An identifier must be a non-empty string.")
        if value.count(":") > 1:
            raise ValueError(f"Invalid Minecraft identifier: {value!r}")
        if ":" in value:
            namespace, path = value.split(":", 1)
        else:
            namespace, path = default_namespace, value
        return cls(namespace, path)

    def __str__(self) -> str:
        return f"{self.namespace}:{self.path}"
