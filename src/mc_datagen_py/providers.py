"""Pythonic providers for vanilla Minecraft 1.21.1 pack resources.

These providers write the same resource files consumed by Minecraft. They do
not require a running game or Java runtime. Registry-aware validation is
intentionally separate because Minecraft's built-in registries/codecs are
versioned game data.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any, Mapping, Sequence

from .identifiers import Identifier
from .resources import Resource, asset_resource, data_resource
from .recipes import (CookingRecipe, ShapedRecipe, ShapelessRecipe, SmithingTransformRecipe, StonecuttingRecipe)
from .loot import LootTable
from .advancements import Advancement
from .asset_components import Model
from .blockstates import BlockState
from .sound_components import SoundDefinitions, SoundEvent
from .nbt import nbt_bytes, parse_snbt, serialize_snbt, read_nbt, write_nbt, convert_nbt_to_snbt, convert_snbt_to_nbt


# Resource locations introduced/renamed for the 1.21 data-pack layout.
DATA_REGISTRIES = frozenset({
    "advancement", "banner_pattern", "chat_type", "damage_type", "dimension_type",
    "enchantment", "enchantment_provider",
    "jukebox_song", "loot_table", "painting_variant", "predicate",
    "trim_material", "trim_pattern", "item_modifier", "recipe",
    "wolf_variant",
})
TAG_REGISTRIES = frozenset({
    "banner_pattern", "block", "damage_type", "enchantment", "entity_type",
    "fluid", "function", "game_event", "item", "painting_variant", "point_of_interest_type",
    "trim_material", "trim_pattern",
})
ASSET_CATEGORIES = frozenset({
    "blockstates", "models/block", "models/item", "lang",
    "particles", "shaders", "font", "atlases", "textures", "sounds",
})


@dataclass(frozen=True, slots=True)
class BinaryResource:
    """An opaque binary pack file, such as an NBT structure or texture."""

    path: Path
    content: bytes

    def __post_init__(self) -> None:
        if self.path.is_absolute() or ".." in self.path.parts:
            raise ValueError("Resource path must stay inside the pack.")

    def write(self, pack_root: Path) -> Path:
        destination = pack_root / self.path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(self.content)
        return destination


@dataclass(frozen=True, slots=True)
class TextResource:
    """A UTF-8 text file such as a Minecraft function."""

    path: Path
    text: str

    def __post_init__(self) -> None:
        if self.path.is_absolute() or ".." in self.path.parts:
            raise ValueError("Resource path must stay inside the pack.")

    def write(self, pack_root: Path) -> Path:
        destination = pack_root / self.path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(self.text, encoding="utf-8", newline="\n")
        return destination


class VanillaProvider:
    """Base provider for one Minecraft resource directory."""

    def __init__(self, project: Any, *, side: str) -> None:
        self.project = project
        self.side = side

    def json(self, category: str, identifier: str | Identifier,
             data: Any) -> Resource:
        if self.side == "data":
            if category not in DATA_REGISTRIES:
                raise ValueError(f"Unsupported 1.21.1 data registry: {category!r}")
            resource = data_resource(identifier, category, data,
                                     default_namespace=self.project.namespace)
        else:
            if category not in ASSET_CATEGORIES:
                raise ValueError(f"Unsupported asset category: {category!r}")
            resource = asset_resource(identifier, category, data,
                                      default_namespace=self.project.namespace)
        return self.project.add(resource)


class ServerDataProvider(VanillaProvider):
    """Server-side vanilla datapack providers."""

    def __init__(self, project: Any) -> None:
        super().__init__(project, side="data")

    def recipe(self, identifier: str | Identifier, data: Mapping[str, Any] | Any) -> Resource:
        """Write raw recipe JSON or any typed recipe builder exposing to_json()."""
        payload = data.to_json() if hasattr(data, "to_json") else data
        if not isinstance(payload, Mapping):
            raise TypeError("Recipe data must be a mapping or typed recipe builder.")
        return self.json("recipe", identifier, payload)

    def shaped_recipe(self, identifier: str | Identifier, recipe: ShapedRecipe) -> Resource:
        return self.recipe(identifier, recipe)

    def shapeless_recipe(self, identifier: str | Identifier, recipe: ShapelessRecipe) -> Resource:
        return self.recipe(identifier, recipe)

    def cooking_recipe(self, identifier: str | Identifier, recipe: CookingRecipe) -> Resource:
        return self.recipe(identifier, recipe)

    def stonecutting_recipe(self, identifier: str | Identifier, recipe: StonecuttingRecipe) -> Resource:
        return self.recipe(identifier, recipe)

    def smithing_transform_recipe(self, identifier: str | Identifier, recipe: SmithingTransformRecipe) -> Resource:
        return self.recipe(identifier, recipe)

    def loot_table(self, identifier: str | Identifier, data: Mapping[str, Any] | LootTable) -> Resource:
        payload = data.to_json() if hasattr(data, "to_json") else data
        if not isinstance(payload, Mapping):
            raise TypeError("Loot table data must be a mapping or LootTable.")
        return self.json("loot_table", identifier, payload)

    def advancement(self, identifier: str | Identifier, data: Mapping[str, Any] | Advancement) -> Resource:
        payload = data.to_json() if hasattr(data, "to_json") else data
        if not isinstance(payload, Mapping):
            raise TypeError("Advancement data must be a mapping or Advancement.")
        return self.json("advancement", identifier, payload)

    def predicate(self, identifier: str | Identifier, data: Mapping[str, Any]) -> Resource:
        return self.json("predicate", identifier, data)

    def item_modifier(self, identifier: str | Identifier, data: Any) -> Resource:
        return self.json("item_modifier", identifier, data)

    def registry_entry(self, registry: str, identifier: str | Identifier,
                       data: Mapping[str, Any]) -> Resource:
        """Generate a supported data-driven registry entry."""
        return self.json(registry, identifier, data)

    def tag(self, registry: str, identifier: str | Identifier,
            values: Sequence[str | Mapping[str, Any]], *, replace: bool = False) -> Resource:
        if registry not in TAG_REGISTRIES:
            raise ValueError(f"Unsupported 1.21.1 tag registry: {registry!r}")
        return self.project.add(data_resource(
            identifier,
            f"tags/{registry}",
            {"replace": replace, "values": list(values)},
            default_namespace=self.project.namespace,
        ))

    def function(self, identifier: str | Identifier, body: str) -> TextResource:
        key = identifier if isinstance(identifier, Identifier) else Identifier.parse(
            identifier, default_namespace=self.project.namespace)
        resource = TextResource(Path("data") / key.namespace / "function" /
                                f"{key.path}.mcfunction", body.rstrip("\n") + "\n")
        return self.project.add(resource)

    def function_tag(self, identifier: str | Identifier,
                     values: Sequence[str], *, replace: bool = False) -> Resource:
        key = identifier if isinstance(identifier, Identifier) else Identifier.parse(
            identifier, default_namespace=self.project.namespace
        )
        resource = Resource(
            Path("data") / key.namespace / "tags" / "function" /
            f"{key.path}.json",
            {"replace": replace, "values": list(values)},
        )
        return self.project.add(resource)

    def structure(self, identifier: str | Identifier, nbt: bytes) -> BinaryResource:
        """Write a binary structure template under data/<namespace>/structure/."""
        key = identifier if isinstance(identifier, Identifier) else Identifier.parse(
            identifier, default_namespace=self.project.namespace)
        resource = BinaryResource(
            Path("data") / key.namespace / "structure" / f"{key.path}.nbt", nbt
        )
        return self.project.add(resource)

    def structure_snbt(
        self,
        identifier: str | Identifier,
        snbt: str,
        *,
        root_name: str = "",
        gzipped: bool = True,
        byteorder: str = "big",
    ) -> BinaryResource:
        """Compile SNBT directly into a binary structure template resource."""
        return self.structure(
            identifier,
            nbt_bytes(snbt, root_name=root_name, gzipped=gzipped, byteorder=byteorder),
        )

    def pack_metadata(self, *, pack_format: int, description: str,
                      supported_formats: Mapping[str, int] | None = None) -> TextResource:
        """Write standalone datapack metadata."""
        if not isinstance(pack_format, int) or isinstance(pack_format, bool) or pack_format < 1:
            raise ValueError("pack_format must be a positive integer.")
        pack: dict[str, Any] = {"pack_format": pack_format, "description": description}
        if supported_formats is not None:
            pack["supported_formats"] = dict(supported_formats)
        body = json.dumps({"pack": pack}, ensure_ascii=False, indent=4) + "\n"
        return self.project.add(TextResource(Path("pack.mcmeta"), body))


class ClientAssetProvider(VanillaProvider):
    """Client-side resource-pack providers."""

    def __init__(self, project: Any) -> None:
        super().__init__(project, side="assets")

    def model(self, identifier: str | Identifier, data: Mapping[str, Any] | Model,
              *, item: bool = False) -> Resource:
        """Write a model using its conventional block/<path> or item/<path> ID.

        The category supplies the directory on disk, so its matching logical
        prefix is stripped from the identifier. Both ``example:block/cube``
        and ``example:cube`` are accepted for block models.
        """
        category = "models/item" if item else "models/block"
        key = identifier if isinstance(identifier, Identifier) else Identifier.parse(
            identifier, default_namespace=self.project.namespace
        )
        logical_prefix = "item/" if item else "block/"
        relative_path = key.path
        if relative_path.startswith(logical_prefix):
            relative_path = relative_path[len(logical_prefix):]
        payload = data.to_json() if isinstance(data, Model) else data
        return self.json(category, Identifier(key.namespace, relative_path), payload)

    def blockstate(self, identifier: str | Identifier, data: BlockState | Mapping[str, Any]) -> Resource:
        """Write a manually defined variants-only blockstate JSON file."""
        key = identifier if isinstance(identifier, Identifier) else Identifier.parse(
            identifier, default_namespace=self.project.namespace
        )
        relative_path = key.path.removeprefix("block/")
        payload = data.to_json() if isinstance(data, BlockState) else data
        if not isinstance(payload, Mapping):
            raise TypeError("Blockstate data must be a BlockState or mapping.")
        if "multipart" in payload:
            raise ValueError("Multipart blockstates are not supported; use variants only.")
        if "variants" not in payload or not isinstance(payload["variants"], Mapping) or not payload["variants"]:
            raise ValueError("Blockstate data must contain a non-empty variants mapping.")
        return self.json("blockstates", Identifier(key.namespace, relative_path), payload)
    def translations(self, locale: str, entries: Mapping[str, str], *,
                     namespace: str | None = None) -> Resource:
        if not locale or any(c not in "abcdefghijklmnopqrstuvwxyz_" for c in locale):
            raise ValueError(f"Invalid language locale: {locale!r}")
        return self.json("lang", f"{namespace or self.project.namespace}:{locale}", entries)

    def particle(self, identifier: str | Identifier,
                 data: Mapping[str, Any]) -> Resource:
        return self.json("particles", identifier, data)

    def sound_definitions(self, definitions: Mapping[str, Any] | SoundDefinitions, *,
                           namespace: str | None = None) -> Resource:
        # sounds.json is at the namespace root, not in assets/<ns>/sounds/.
        target_namespace = namespace or self.project.namespace
        source = definitions.to_json() if isinstance(definitions, SoundDefinitions) else {
            key: value.to_json() if isinstance(value, SoundEvent) else value
            for key, value in definitions.items()
        }
        payload: dict[str, Any] = {}
        for event_id, definition in source.items():
            if not isinstance(event_id, str) or not event_id:
                raise ValueError("Sound event identifiers must be non-empty strings.")
            if ":" in event_id:
                event_namespace, event_name = event_id.split(":", 1)
                if event_namespace != target_namespace or not event_name:
                    raise ValueError(
                        f"Sound event {event_id!r} must belong to namespace {target_namespace!r}."
                    )
            else:
                event_name = event_id
            if event_name in payload:
                raise ValueError(f"Duplicate sound event after namespace normalization: {event_name!r}.")
            payload[event_name] = definition
        resource = Resource(Path("assets") / target_namespace / "sounds.json", payload)
        return self.project.add(resource)

    def atlas(self, identifier: str | Identifier,
              sources: Sequence[Mapping[str, Any]]) -> Resource:
        return self.json("atlases", identifier, {"sources": list(sources)})

    def font(self, identifier: str | Identifier,
             providers: Sequence[Mapping[str, Any]]) -> Resource:
        return self.json("font", identifier, {"providers": list(providers)})

    def raw_asset(self, relative_path: str | Path, content: bytes, *,
                  namespace: str | None = None) -> "BinaryResource":
        """Register a non-JSON asset such as a texture, sound, or font file."""
        path = Path(relative_path)
        if path.is_absolute() or ".." in path.parts:
            raise ValueError("Asset path must stay inside the pack.")
        resource = BinaryResource(Path("assets") / (namespace or self.project.namespace) / path, content)
        return self.project.add(resource)

    def pack_metadata(self, *, pack_format: int, description: str,
                      supported_formats: Mapping[str, int] | None = None) -> TextResource:
        """Write pack.mcmeta for a standalone datapack/resource pack."""
        if not isinstance(pack_format, int) or isinstance(pack_format, bool) or pack_format < 1:
            raise ValueError("pack_format must be a positive integer.")
        pack: dict[str, Any] = {"pack_format": pack_format, "description": description}
        if supported_formats is not None:
            pack["supported_formats"] = dict(supported_formats)
        body = json.dumps({"pack": pack}, ensure_ascii=False, indent=4) + "\n"
        return self.project.add(TextResource(Path("pack.mcmeta"), body))


class DevelopmentProvider:
    """Utilities for source-side development data, not runtime pack resources.

    SNBT conversion and binary NBT support are optional extras and are kept
    out of the core package so ordinary JSON datagen has no dependencies.
    """

    @staticmethod
    def write_snbt(path: str | Path, text: str) -> Path:
        destination = Path(path)
        if destination.suffix != ".snbt":
            raise ValueError("Development SNBT inputs must use .snbt.")
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(text.rstrip("\n") + "\n", encoding="utf-8")
        return destination

    parse_snbt = staticmethod(parse_snbt)
    serialize_snbt = staticmethod(serialize_snbt)
    read_nbt = staticmethod(read_nbt)
    write_nbt = staticmethod(write_nbt)
    convert_nbt_to_snbt = staticmethod(convert_nbt_to_snbt)
    convert_snbt_to_nbt = staticmethod(convert_snbt_to_nbt)


class ReportProvider:
    """Write caller-supplied registry/report snapshots as JSON.

    Vanilla's reports command introspects the running game's registries. This
    Python implementation accepts exported data; it cannot discover modded or
    runtime registries without a game-side export.
    """

    def __init__(self, output: str | Path) -> None:
        self.output = Path(output)

    def report(self, name: str, data: Mapping[str, Any]) -> Path:
        if not name or "/" in name or "\\" in name or name in {".", ".."}:
            raise ValueError(f"Invalid report name: {name!r}")
        destination = self.output / f"{name}.json"
        destination.parent.mkdir(parents=True, exist_ok=True)
        import json
        destination.write_text(json.dumps(data, ensure_ascii=False, indent=4) + "\n",
                               encoding="utf-8")
        return destination


class VanillaDatagen:
    """Convenient access to all vanilla provider groups."""

    def __init__(self, project: Any) -> None:
        self.server = ServerDataProvider(project)
        self.client = ClientAssetProvider(project)
        self.development = DevelopmentProvider()
        self.reports = ReportProvider(Path(project.output) / "reports")
