"""NeoForge 1.21.1 resource and datapack providers.

These helpers emit NeoForge's documented JSON resource layouts. They do not
attempt to register Java-side codecs or custom registries in a running game.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping, Sequence

from .identifiers import Identifier
from .providers import ClientAssetProvider, ServerDataProvider, TextResource
from .resources import Resource, data_resource


class NeoForgeDataProvider:
    """NeoForge-specific server resources for mod and datapack projects."""

    def __init__(self, project: Any) -> None:
        self.project = project

    def _json(self, identifier: str | Identifier, registry: str,
              data: Mapping[str, Any]) -> Resource:
        resource = data_resource(identifier, registry, data,
                                 default_namespace=self.project.namespace)
        return self.project.add(resource)

    def loot_modifier(self, identifier: str | Identifier,
                      data: Mapping[str, Any]) -> Resource:
        """Write data/<namespace>/loot_modifiers/<path>.json."""
        return self._json(identifier, "loot_modifiers", data)

    def global_loot_modifiers(self, entries: Sequence[str], *,
                              replace: bool = False) -> Resource:
        """Write NeoForge's global loot modifier ordering file.

        The special namespace is always 'neoforge', as required by NeoForge.
        """
        for entry in entries:
            Identifier.parse(entry, default_namespace=self.project.namespace)
        return self._json(
            "neoforge:global_loot_modifiers",
            "loot_modifiers",
            {"replace": replace, "entries": list(entries)},
        )

    def data_map(self, map_id: str | Identifier,
                 registry_id: str | Identifier,
                 values: Mapping[str, Any], *,
                 replace: bool = False,
                 remove: Sequence[str] = ()) -> Resource:
        """Write a NeoForge data map with its required values wrapper.

        The path is data/<map-ns>/data_maps/<registry-ns>/<registry-path>/<map-path>.json;
        the registry namespace segment is omitted for the minecraft namespace.
        """
        map_key = map_id if isinstance(map_id, Identifier) else Identifier.parse(
            map_id, default_namespace=self.project.namespace)
        registry_key = registry_id if isinstance(registry_id, Identifier) else Identifier.parse(
            registry_id, default_namespace="minecraft")
        registry_root = Path() if registry_key.namespace == "minecraft" else Path(registry_key.namespace)
        path = (Path("data") / map_key.namespace / "data_maps" /
                registry_root / registry_key.path / f"{map_key.path}.json")
        payload: dict[str, Any] = {"values": dict(values)}
        if replace:
            payload["replace"] = True
        if remove:
            payload["remove"] = list(remove)
        return self.project.add(Resource(path, payload))

    def registry_entry(self, registry_id: str | Identifier,
                       identifier: str | Identifier,
                       data: Mapping[str, Any]) -> Resource:
        """Write a modded/NeoForge datapack registry entry.

        registry_id is a namespaced registry key, e.g. 'examplemod:custom_registry'. The namespace and path become the
        directory between the data namespace and the entry identifier.
        """
        registry_key = registry_id if isinstance(registry_id, Identifier) else Identifier.parse(
            registry_id, default_namespace="minecraft")
        key = identifier if isinstance(identifier, Identifier) else Identifier.parse(
            identifier, default_namespace=self.project.namespace)
        registry_root = (Path() if registry_key.namespace == "minecraft"
                         else Path(registry_key.namespace))
        return self.project.add(Resource(
            Path("data") / key.namespace / registry_root /
            registry_key.path / f"{key.path}.json", data
        ))

    def tag(self, registry_id: str | Identifier, tag_id: str | Identifier,
            values: Sequence[str | Mapping[str, Any]], *,
            replace: bool = False) -> Resource:
        """Write tags for vanilla or modded registries."""
        registry_key = registry_id if isinstance(registry_id, Identifier) else Identifier.parse(
            registry_id, default_namespace="minecraft")
        tag_key = tag_id if isinstance(tag_id, Identifier) else Identifier.parse(
            tag_id, default_namespace=self.project.namespace)
        registry_root = (Path() if registry_key.namespace == "minecraft"
                         else Path(registry_key.namespace))
        return self.project.add(Resource(
            Path("data") / tag_key.namespace / "tags" /
            registry_root / registry_key.path / f"{tag_key.path}.json",
            {"replace": replace, "values": list(values)},
        ))

    def pack_metadata(self, *, pack_format: int, description: str,
                      supported_formats: Mapping[str, int] | None = None) -> TextResource:
        """Write standalone datapack metadata (not needed in a mod jar)."""
        if not isinstance(pack_format, int) or isinstance(pack_format, bool) or pack_format < 1:
            raise ValueError("pack_format must be a positive integer.")
        pack: dict[str, Any] = {"pack_format": pack_format, "description": description}
        if supported_formats is not None:
            pack["supported_formats"] = dict(supported_formats)
        import json
        body = json.dumps({"pack": pack}, ensure_ascii=False, indent=4) + "\n"
        return self.project.add(TextResource(Path("pack.mcmeta"), body))


class NeoForgeDatagen:
    """Combined vanilla + NeoForge providers for a 1.21.1 mod or datapack."""

    def __init__(self, project: Any) -> None:
        self.project = project
        self.server = ServerDataProvider(project)
        self.client = ClientAssetProvider(project)
        self.neoforge = NeoForgeDataProvider(project)

    def generate(self) -> tuple[Path, ...]:
        """Write every registered mod or pack resource."""
        return self.project.generate()

    @classmethod
    def for_mod_resources(cls, output: str | Path, *, modid: str) -> NeoForgeDatagen:
        """Target a mod's src/main/resources directory.

        Set output to the resources directory itself. Namespace-aware asset and
        data APIs can then generate this mod's namespace and any dependency
        namespaces. Mod jars get synthetic pack metadata from NeoForge, so no
        pack.mcmeta is generated unless explicitly requested.
        """
        from .project import DatagenProject
        return cls(DatagenProject(output, namespace=modid))

    @classmethod
    def for_datapack(cls, output: str | Path, *, namespace: str,
                     description: str = "Generated with MCDatagenPy") -> NeoForgeDatagen:
        """Target a standalone datapack directory."""
        from .project import DatagenProject
        return cls(DatagenProject(output, namespace=namespace, description=description))
