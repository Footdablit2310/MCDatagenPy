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
from .worldgen import (Biome, ConfiguredCarver, ConfiguredFeature, NoiseSettings, PlacedFeature, Structure, StructureSet)
from .asset_components import BlockState, Model
from .sound_components import SoundDefinitions, SoundEvent
from .nbt import nbt_bytes, parse_snbt, serialize_snbt, read_nbt, write_nbt, convert_nbt_to_snbt, convert_snbt_to_nbt


# Resource locations introduced/renamed for the 1.21 data-pack layout.
DATA_REGISTRIES = frozenset({
    "advancement", "banner_pattern", "chat_type", "damage_type",
    "dimension", "dimension_type", "enchantment", "enchantment_provider",
    "jukebox_song", "loot_table", "painting_variant", "predicate",
    "item_modifier", "recipe", "structure",
    "wolf_variant", "worldgen/biome", "worldgen/configured_carver",
    "worldgen/configured_feature", "worldgen/density_function",
    "worldgen/flat_level_generator_preset", "worldgen/noise",
    "worldgen/noise_settings", "worldgen/placed_feature",
    "worldgen/processor_list", "worldgen/structure",
    "worldgen/structure_set", "worldgen/template_pool",
    "worldgen/world_preset",
    "tags/block", "tags/item", "tags/entity_type", "tags/fluid",
    "tags/game_event", "tags/function", "tags/worldgen/biome",
    "tags/worldgen/configured_carver", "tags/worldgen/configured_feature",
    "tags/worldgen/placed_feature", "tags/worldgen/structure",
    "tags/worldgen/structure_set",
    "loot_modifiers", "neoforge/biome_modifier",
})
TAG_REGISTRIES = frozenset({
    "block", "item", "entity_type", "fluid", "game_event", "function",
    "worldgen/biome", "worldgen/configured_carver",
    "worldgen/configured_feature", "worldgen/placed_feature",
    "worldgen/structure", "worldgen/structure_set",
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
             data: Mapping[str, Any]) -> Resource:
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

    def item_modifier(self, identifier: str | Identifier, data: Mapping[str, Any]) -> Resource:
        return self.json("item_modifier", identifier, data)

    def registry_entry(self, registry: str, identifier: str | Identifier,
                       data: Mapping[str, Any]) -> Resource:
        """Generate a data-driven registry entry (including worldgen)."""
        return self.json(registry, identifier, data)

    def biome(self, identifier: str | Identifier, biome: Biome | Mapping[str, Any]) -> Resource:
        return self.registry_entry("worldgen/biome", identifier,
                                   biome.to_json() if hasattr(biome, "to_json") else biome)

    def configured_feature(self, identifier: str | Identifier,
                           feature: ConfiguredFeature | Mapping[str, Any]) -> Resource:
        return self.registry_entry("worldgen/configured_feature", identifier,
                                   feature.to_json() if hasattr(feature, "to_json") else feature)

    def placed_feature(self, identifier: str | Identifier,
                       feature: PlacedFeature | Mapping[str, Any]) -> Resource:
        return self.registry_entry("worldgen/placed_feature", identifier,
                                   feature.to_json() if hasattr(feature, "to_json") else feature)

    def configured_carver(self, identifier: str | Identifier,
                          carver: ConfiguredCarver | Mapping[str, Any]) -> Resource:
        return self.registry_entry("worldgen/configured_carver", identifier,
                                   carver.to_json() if hasattr(carver, "to_json") else carver)

    def worldgen_structure(self, identifier: str | Identifier,
                           structure: Structure | Mapping[str, Any]) -> Resource:
        return self.registry_entry("worldgen/structure", identifier,
                                   structure.to_json() if hasattr(structure, "to_json") else structure)

    def structure_set(self, identifier: str | Identifier,
                      structure_set: StructureSet | Mapping[str, Any]) -> Resource:
        return self.registry_entry("worldgen/structure_set", identifier,
                                   structure_set.to_json() if hasattr(structure_set, "to_json") else structure_set)

    def noise_settings(self, identifier: str | Identifier,
                       settings: NoiseSettings | Mapping[str, Any]) -> Resource:
        return self.registry_entry("worldgen/noise_settings", identifier,
                                   settings.to_json() if hasattr(settings, "to_json") else settings)

    def tag(self, registry: str, identifier: str | Identifier,
            values: Sequence[str | Mapping[str, Any]], *, replace: bool = False) -> Resource:
        if registry not in TAG_REGISTRIES:
            raise ValueError(f"Unsupported 1.21.1 tag registry: {registry!r}")
        return self.json(f"tags/{registry}", identifier,
                         {"replace": replace, "values": list(values)})

    def function(self, identifier: str | Identifier, body: str) -> TextResource:
        key = identifier if isinstance(identifier, Identifier) else Identifier.parse(
            identifier, default_namespace=self.project.namespace)
        resource = TextResource(Path("data") / key.namespace / "function" /
                                f"{key.path}.mcfunction", body.rstrip("\n") + "\n")
        return self.project.add(resource)

    def function_tag(self, identifier: str | Identifier,
                     values: Sequence[str], *, replace: bool = False) -> Resource:
        return self.json("tags/function", identifier,
                         {"replace": replace, "values": list(values)})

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
        if pack_format < 1:
            raise ValueError("pack_format must be positive.")
        pack: dict[str, Any] = {"pack_format": pack_format, "description": description}
        if supported_formats is not None:
            pack["supported_formats"] = dict(supported_formats)
        body = json.dumps({"pack": pack}, ensure_ascii=False, indent=4) + "\n"
        return self.project.add(TextResource(Path("pack.mcmeta"), body))


class ClientAssetProvider(VanillaProvider):
    """Client-side resource-pack providers."""

    def __init__(self, project: Any) -> None:
        super().__init__(project, side="assets")

    def blockstate(self, identifier: str | Identifier,
                   variants: Mapping[str, Any] | BlockState | None = None,
                   *, multipart: Sequence[Mapping[str, Any]] | None = None) -> Resource:
        if isinstance(variants, BlockState):
            if multipart is not None:
                raise ValueError("Do not pass multipart separately when using BlockState.")
            data = variants.to_json()
        else:
            data: dict[str, Any] = {}
            if variants is not None:
                data["variants"] = dict(variants)
            if multipart is not None:
                data["multipart"] = list(multipart)
            if not data:
                raise ValueError("A blockstate needs variants or multipart definitions.")
        return self.json("blockstates", identifier, data)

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
        payload = definitions.to_json() if isinstance(definitions, SoundDefinitions) else {
            key: value.to_json() if isinstance(value, SoundEvent) else value
            for key, value in definitions.items()
        }
        resource = Resource(Path("assets") / (namespace or self.project.namespace) / "sounds.json",
                            payload)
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
        if pack_format < 1:
            raise ValueError("pack_format must be positive.")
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
