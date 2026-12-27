# MCDatagenPy

Pythonic Minecraft vanilla datapack and resource-pack generation for Minecraft **1.21.1**.

MCDatagenPy writes Minecraft-compatible pack files directly from Python. It does not launch Minecraft, require Java, or wrap Mojang's Java datagen classes.

## Versioning

Versions use `MCver.Projectver`. The current version is **`1.21.1.0.1.0`**:
- Minecraft version: `1.21.1`
- MCDatagenPy version: `0.1.0`

## Installation

```bash
python -m pip install mc-datagen-py
```

## Quick start

```python
from mc_datagen_py import DatagenProject, VanillaDatagen, ShapedRecipe, ItemStack

project = DatagenProject("generated", namespace="example")
datagen = VanillaDatagen(project)

datagen.server.shaped_recipe(
    "example:iron_tool",
    ShapedRecipe(
        pattern=("III", " S ", " S "),
        key={"I": "minecraft:iron_ingot", "S": "minecraft:stick"},
        result=ItemStack("example:iron_tool"),
        category="equipment",
    ),
)
project.generate()
```

## Provider groups

- `datagen.server`: recipes, loot tables, advancements, predicates, item modifiers, tags, functions, structures, and data-driven registry entries.
- `datagen.client`: blockstates, block/item models, translations, particles, sounds, atlases, fonts, raw binary assets, and pack metadata.
- `datagen.development`: source-side development helpers.
- `datagen.reports`: write externally exported report/registry snapshots.

### Typed recipe builders

The `Ingredient`, `ItemStack`, `ShapedRecipe`, `ShapelessRecipe`, `CookingRecipe`, `StonecuttingRecipe`, and `SmithingTransformRecipe` classes provide Pythonic recipe construction and basic structural validation.

```python
from mc_datagen_py import DatagenProject, VanillaDatagen, Ingredient, ItemStack, ShapedRecipe

project = DatagenProject("generated", namespace="example")
datagen = VanillaDatagen(project)

recipe = ShapedRecipe(
    pattern=("III", " S ", " S "),
    key={
        "I": Ingredient(tag="minecraft:iron_ingots"),
        "S": Ingredient(item="minecraft:stick"),
    },
    result=ItemStack("example:tool"),
    category="equipment",
)
datagen.server.shaped_recipe("example:tool", recipe)
project.generate()
```

### Typed loot tables

Use `LootTable`, `LootPool`, and `LootEntry` for structured loot-table output. Entry conditions, loot functions, and number providers can be supplied as vanilla JSON objects while the outer structure remains typed.

```python
from mc_datagen_py import LootEntry, LootPool, LootTable

loot = LootTable(
    "minecraft:block",
    pools=(LootPool(entries=(LootEntry.item("minecraft:diamond"),)),),
)
datagen.server.loot_table("example:blocks/test", loot)
```

### Typed loot conditions, functions, and number providers

Attach typed conditions and functions to loot tables, pools, and entries. Common condition builders include `random_chance`, `killed_by_player`, `survives_explosion`, `weather_check`, `time_check`, `location_check`, `match_tool`, `entity_properties`, `value_check`, `table_bonus`, `all_of`, `any_of`, and `inverted`.

Common function builders include `set_count`, `set_damage`, `enchant_with_levels`, `enchant_randomly`, `set_components`, `copy_components`, `looting_enchant`, `limit_count`, `explosion_decay`, and `furnace_smelt`. `LootCondition.of()` and `LootFunction.of()` allow additional codec types and fields.

Number providers include `ConstantNumber`, `UniformNumber`, `BinomialNumber`, `ScoreNumber`, `StorageNumber`, and `EnchantmentLevelNumber`. Raw JSON mappings remain supported for forward compatibility and modded codecs.

```python
from mc_datagen_py import LootCondition, LootEntry, LootFunction, LootPool, LootTable, UniformNumber

loot = LootTable(
    "minecraft:block",
    pools=(LootPool(
        entries=(LootEntry.item(
            "minecraft:diamond",
            conditions=(LootCondition.killed_by_player(),),
        ),),
        rolls=UniformNumber(1, 2),
        functions=(LootFunction.set_count(UniformNumber(1, 3)),),
    ),),
)
datagen.server.loot_table("example:blocks/ore", loot)
```
### Typed advancement triggers, criteria, and rewards

Use `AdvancementTrigger` to build common vanilla triggers such as `tick`, `impossible`, `inventory_changed`, `consume_item`, `player_killed_entity`, `entity_killed_player`, `recipe_crafted`, `effects_changed`, `changed_dimension`, `location`, and `enter_block`. Use `AdvancementTrigger.of("minecraft:…", **conditions)` for any other trigger and its 1.21.1 condition codec.

Wrap a trigger in `AdvancementCriterion` and assign it a criterion name in `Advancement.criteria`. `AdvancementRewards` provides typed experience, loot-table, recipe, and function rewards. Existing raw JSON criteria and rewards remain supported.

```python
from mc_datagen_py import Advancement, AdvancementCriterion, AdvancementRewards, AdvancementTrigger

advancement = Advancement(
    criteria={
        "found_diamond": AdvancementCriterion(
            AdvancementTrigger.inventory_changed(
                items=({"items": ["minecraft:diamond"]},),
            )
        )
    },
    rewards=AdvancementRewards(
        experience=25,
        loot=("example:bonus",),
        function="example:reward",
    ),
)
datagen.server.advancement("example:found_diamond", advancement)
```

### Typed advancements

`Advancement` and `AdvancementDisplay` provide typed outer structures and validate criterion requirements. Trigger conditions and rewards remain ordinary Minecraft JSON mappings so the API can cover vanilla triggers without freezing their full schema into Python classes.

### Typed world-generation entries

World-generation providers have typed outer builders for biomes, configured
features, placed features, configured carvers, structures, structure sets, and
noise settings. Codec-specific configuration remains a mapping so the API can
represent vanilla and modded data without hard-coding every codec field.
Raw mappings are accepted by the same provider methods.

```python
from mc_datagen_py import ConfiguredFeature, PlacedFeature

datagen.server.configured_feature(
    "example:ore",
    ConfiguredFeature("minecraft:ore", {
        "size": 8,
        "discard_chance_on_air_exposure": 0.0,
    }),
)
datagen.server.placed_feature(
    "example:ore",
    PlacedFeature("example:ore", (
        {"type": "minecraft:count", "count": 12},
        {"type": "minecraft:in_square"},
        {"type": "minecraft:biome"},
    )),
)
```

The worldgen structure JSON provider is named `worldgen_structure()` to
distinguish it from `structure()`, which writes binary NBT structure templates.
These builders perform structural checks, not Minecraft codec validation.

### Typed block models and blockstates

The client provider accepts typed `Model`, `ModelElement`, and `ModelFace`
objects for block and item models, plus `BlockState` for variants and
multipart definitions. Display transforms, overrides, and multipart conditions
remain mappings so less-common and modded model data stays expressible.

```python
from mc_datagen_py import BlockState, Model, ModelElement, ModelFace

datagen.client.model(
    "example:block/stone",
    Model(
        parent="minecraft:block/block",
        textures={"all": "example:block/stone"},
        elements=(
            ModelElement(
                from_=(0, 0, 0),
                to=(16, 16, 16),
                faces={
                    side: ModelFace("#all", cullface=side)
                    for side in ("down", "up", "north", "south", "west", "east")
                },
            ),
        ),
    ),
)
datagen.client.blockstate(
    "example:stone",
    BlockState(variants={"": {"model": "example:block/stone"}}),
)
```

The same `model()` method handles item models with `item=True`. Raw JSON
mappings remain accepted by both model and blockstate provider methods.

### Typed sound definitions

Use `SoundDefinitions`, `SoundEvent`, and `SoundEntry` to build
`sounds.json`. File entries use Minecraft's string shorthand when no extra
properties are needed; event references and entries with playback options use
objects. Raw mappings remain supported.

```python
from mc_datagen_py import SoundDefinitions, SoundEntry, SoundEvent

datagen.client.sound_definitions(SoundDefinitions({
    "example:machine.start": SoundEvent(
        sounds=(
            SoundEntry.file("example:machine/start", volume=0.8, pitch=1.1),
            SoundEntry.event("example:machine.loop"),
        ),
        subtitle="subtitles.example.machine_start",
    ),
}))
```

### Raw JSON and binary resources

Typed builders are optional. Any supported JSON resource can still be emitted directly:

```python
datagen.server.loot_table("example:blocks/test", {
    "type": "minecraft:block",
    "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": "minecraft:diamond"}]}],
})
```

Binary assets and pre-encoded structure templates can be registered as bytes with `raw_asset()` and `structure()`. For SNBT-backed structures, use `structure_snbt()`; it compiles the text to binary NBT before registering the resource.

## Scope and compatibility

The project is being implemented as a Python-native counterpart to vanilla datagen. The provider layer covers common 1.21.1 resource locations, but **full parity is not complete**.

- Recipe builders currently cover the common crafting, cooking, stonecutting, and smithing-transform families.
- Loot-table builders cover item, tag, empty, dynamic, and loot-table-reference entries, plus alternatives/group/sequence composites and common typed conditions/functions/number providers.
- World-generation builders validate common outer structures; codec-specific fields and comprehensive Minecraft codec validation remain extensible raw JSON mappings.
- Client asset builders provide typed outer structures for block/item models, model elements/faces, and blockstates; uncommon display, override, and multipart payloads remain mappings.
- SNBT parsing/serialization and binary NBT conversion are available through the optional `nbt` extra (`pip install mc-datagen-py[nbt]`). The core package remains dependency-free for NBT. The helper uses `nbtlib` for SNBT grammar and NBT tag encoding; structure generation can accept either pre-encoded bytes or SNBT text.
- Reports accept exported data and cannot introspect live vanilla or modded registries without a game-side export.
- Minecraft's versioned codecs and runtime registries are not embedded in this pure-Python package.

Provider APIs and validation will expand incrementally, with Minecraft 1.21.1 as the compatibility target.

## SNBT and binary NBT

Install the optional NBT support when you need to compile or inspect structure templates:

```bash
python -m pip install 'mc-datagen-py[nbt]'
```

```python
from mc_datagen_py import DataPack, DevelopmentProvider

pack = DataPack("build/datapack", namespace="example", pack_format=48)
snbt = '{DataVersion: 3955, size: [I; 1, 1, 1], blocks: [], palette: []}'
pack.server.structure_snbt("example:tiny", snbt)
pack.generate()

# Convert between editable SNBT text and binary NBT files.
DevelopmentProvider.convert_snbt_to_nbt("structure.snbt", "structure.nbt")
DevelopmentProvider.convert_nbt_to_snbt("structure.nbt", "roundtrip.snbt")
```

Conversion defaults to gzip-compressed, big-endian NBT, which is the common format for Minecraft structure files. The conversion helpers also expose `gzipped=False` and `byteorder="little"` for other NBT files. SNBT inputs must have a compound root tag. The original `write_snbt()` helper remains available for writing source text without parsing it.

## Development

```bash
python -m pip install -e ".[dev]"
python -m pytest
```

## License

MIT


## NeoForge 1.21.1 support

Use `NeoForgeDatagen` when generating a mod's resources or a standalone datapack:

```python
from mc_datagen_py import NeoForgeDatagen

# For a mod: point at src/main/resources.
datagen = NeoForgeDatagen.for_mod_resources(
    "src/main/resources",
    modid="examplemod",
)

# Assets and data can use the mod namespace or dependency namespaces.
datagen.client.model(
    "examplemod:copper_part",
    {"parent": "minecraft:block/cube_all"},
)
datagen.client.model(
    "othermod:shared_part",
    {"parent": "minecraft:block/cube_all"},
)

datagen.neoforge.biome_modifier(
    "examplemod:add_ore",
    {"type": "neoforge:add_features", "biomes": "#minecraft:is_overworld",
     "features": "examplemod:ore", "step": "underground_ores"},
)
```

NeoForge-specific data providers currently include:
- Biome modifier JSON at `data/<namespace>/neoforge/biome_modifier/`.
- Global loot modifier JSON at `data/<namespace>/loot_modifiers/` and the shared index at `data/neoforge/loot_modifiers/global_loot_modifiers.json`.
- Data maps at `data/<map-namespace>/data_maps/<registry-namespace>/<registry-path>/<map-path>.json`.
- Entries and tags for custom/NeoForge datapack registries.
- Standalone datapack `pack.mcmeta` generation.

For a mod project, write directly into `src/main/resources`. NeoForge synthesizes pack metadata for mod resources, so this mode does not create `pack.mcmeta` automatically. For a standalone datapack, use `NeoForgeDatagen.for_datapack(...)` and call `datagen.neoforge.pack_metadata(...)` with the target version's data-pack format. The same project can write multiple namespaces, which is important when overriding or extending resources owned by dependencies.

This is file generation, not Java-side registry or codec registration. Custom NeoForge registries and loot modifier types must still be registered by the mod; MCDatagenPy can generate their JSON once the resource format is known.


## High-level standalone packs

Use `DataPack` and `ResourcePack` when you want MCDatagenPy to manage the output project and generate `pack.mcmeta` for you:

```python
from mc_datagen_py import DataPack, ResourcePack

data = DataPack(
    "build/datapack",
    namespace="example",
    pack_format=48,
    description="Generated datapack",
)
data.server.function("example:load", "say loaded")
data.neoforge.biome_modifier(
    "example:add_feature",
    {"type": "neoforge:add_features", "biomes": "#minecraft:is_overworld",
     "features": "example:ore", "step": "underground_ores"},
)
data.generate()
data.package("build/datapack.zip", generate=False)

assets = ResourcePack(
    "build/resourcepack",
    namespace="example",
    pack_format=34,
    description="Generated resource pack",
)
assets.client.translations("en_us", {"item.example.test": "Test"})
assets.generate()
assets.package("build/resourcepack.zip", generate=False)
```

The `pack_format` values are explicit because they depend on the target Minecraft release and pack type. The ZIP contains the pack root contents directly, including `pack.mcmeta`, rather than an extra enclosing directory. Lower-level `DatagenProject`, `VanillaDatagen`, and `NeoForgeDatagen` APIs remain available when you need more control.


## Command-line interface

The CLI can validate and package an already-generated pack directory. It does not
launch Minecraft or require Java.

### Validate

    mc-datagen-py validate ./build/datapack
    mc-datagen-py validate ./build/resourcepack --type resourcepack
    mc-datagen-py validate ./build/datapack --strict
    mc-datagen-py validate ./build/datapack --format json

The type is inferred from data/ (datapack) or assets/ (resource pack).
If both directories exist, pass --type explicitly. Validation checks
pack.mcmeta, the selected pack directory, UTF-8 JSON syntax, namespace
directory names, datapack tag entry structure and identifiers, plus local
resource-pack model, parent, texture, and sound-file references when their
namespace is included in the pack. Missing in-pack references are warnings;
external namespaces (including vanilla and mod dependencies) are left alone.
Sound event entries are checked for valid structure and local file entries are
resolved to .ogg files; event-to-event references are not treated as files.
It reports file paths and JSON paths where applicable. Exit status is zero for
success and nonzero for validation failures; strict mode also fails on warnings.

Validation is static. It does not run Minecraft's versioned codecs, load live
registries, or guarantee that every resource will work in-game.

### Package

    mc-datagen-py package ./build/datapack --type datapack
    mc-datagen-py package ./build/resourcepack --type resourcepack
    mc-datagen-py package ./build/datapack --type datapack --output ./dist/example.zip
    mc-datagen-py package ./build/datapack --type datapack --strict --overwrite

Packaging validates first by default and creates a ZIP with pack contents at
the archive root (no enclosing directory). It includes pack.mcmeta, the
selected data/ or assets/ tree, and an optional pack.png. It never generates
or modifies pack resources. Use --no-validate to skip the pre-packaging
validation, --strict to fail on warnings, and --overwrite to replace an
existing archive. By default, the archive is written beside the source
directory as <directory-name>.zip.
