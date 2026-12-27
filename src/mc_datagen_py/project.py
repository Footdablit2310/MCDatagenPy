"""Datagen project orchestration."""

from __future__ import annotations

from pathlib import Path

from .resources import Resource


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
        if not namespace:
            raise ValueError("A default namespace is required.")
        if pack_format is not None and pack_format < 1:
            raise ValueError("pack_format must be a positive integer.")
        self.output = Path(output)
        self.namespace = namespace
        self.pack_format = pack_format
        self.description = description
        self._resources: dict[Path, Resource] = {}

    @property
    def resources(self) -> tuple[Resource, ...]:
        return tuple(self._resources.values())

    def add(self, resource: Resource) -> Resource:
        """Register a resource, rejecting accidental path collisions."""
        previous = self._resources.get(resource.path)
        if previous is not None:
            raise ValueError(f"Two resources target the same path: {resource.path}")
        self._resources[resource.path] = resource
        return resource

    def extend(self, resources: list[Resource] | tuple[Resource, ...]) -> None:
        for resource in resources:
            self.add(resource)

    def generate(self) -> tuple[Path, ...]:
        """Write all registered resources and return their output paths."""
        written = [resource.write(self.output) for resource in self._resources.values()]
        return tuple(written)
