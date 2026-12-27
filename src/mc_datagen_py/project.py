"""Datagen project orchestration."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

from .resources import Resource
from .identifiers import Identifier


class WritableResource(Protocol):
    path: Path

    def write(self, pack_root: Path) -> Path: ...


class DatagenProject:
    """Collect and write generated resources for one datapack/resource pack."""

    def __init__(
        self,
        output: str | Path,
        *,
        namespace: str,
        pack_format: int | None = None,
        description: str = "Generated with MCDatagenPy",
    ) -> None:
        if not isinstance(namespace, str) or not namespace:
            raise ValueError("A default namespace is required.")
        Identifier(namespace, "validation")
        if pack_format is not None and (
            not isinstance(pack_format, int) or isinstance(pack_format, bool) or pack_format < 1
        ):
            raise ValueError("pack_format must be a positive integer.")
        self.output = Path(output)
        self.namespace = namespace
        self.pack_format = pack_format
        self.description = description
        self._resources: dict[Path, WritableResource] = {}

    @property
    def resources(self) -> tuple[WritableResource, ...]:
        return tuple(self._resources.values())

    def add(self, resource: WritableResource) -> WritableResource:
        """Register a resource, rejecting accidental path collisions."""
        if resource.path in self._resources:
            raise ValueError(f"Two resources target the same path: {resource.path}")
        for existing in self._resources:
            if existing in resource.path.parents or resource.path in existing.parents:
                raise ValueError(
                    f"Resource path conflicts with an existing file path: {resource.path}"
                )
        self._resources[resource.path] = resource
        return resource

    def extend(self, resources: list[WritableResource] | tuple[WritableResource, ...]) -> None:
        for resource in resources:
            self.add(resource)

    def validate(self) -> tuple[Path, ...]:
        """Preflight registered resources without writing them to disk.

        Returns the resource paths after checking safe relative paths and
        verifying that JSON resources can be serialized.
        """
        checked: list[Path] = []
        for path, resource in self._resources.items():
            if path.is_absolute() or ".." in path.parts:
                raise ValueError(f"Resource path must stay inside the pack: {path}")
            render = getattr(resource, "render", None)
            if callable(render):
                render()
            checked.append(path)
        return tuple(checked)

    def generate(self) -> tuple[Path, ...]:
        """Write all registered resources and return their output paths."""
        self.validate()
        return tuple(resource.write(self.output) for resource in self._resources.values())
