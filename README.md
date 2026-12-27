# MCDatagenPy

**Python-native Minecraft datapack, resource-pack, and NeoForge resource generation for Minecraft 1.21.1.**

MCDatagenPy creates the files Minecraft loads from Python objects and JSON-compatible mappings. It does not start Minecraft, require a Java runtime, invoke Mojang's Java datagen classes, or attempt to mirror every game codec in Python.

- **Minecraft target:** 1.21.1
- **Python:** 3.11+
- **Distribution:** `mc-datagen-py`
- **Import name:** `mc_datagen_py`
- **License:** MIT

## Contents

- [Installation](#installation)
- [Quick start](#quick-start)
- [Choose an API level](#choose-an-api-level)
- [Generating recipes](#generating-recipes)
- [Generating loot tables](#generating-loot-tables)
- [Generating advancements](#generating-advancements)
- [Generating client assets](#generating-client-assets)
- [Blockstate variants](docs/blockstates.md)
- [Generating sounds](#generating-sounds)
- [NBT and SNBT](#nbt-and-snbt)
- [Tags, functions, predicates, and modifiers](#tags-functions-predicates-and-modifiers)
- [NeoForge projects](#neoforge-projects)
- [Standalone packs](#standalone-packs)
- [CLI: validation and packaging](#cli-validation-and-packaging)
- [Validation limitations](#validation-limitations)
- [Versioning](#versioning)
- [Development](#development)
- [Wiki format audit](#documentation-map)
- [Project scope](#project-scope)
- [Documentation map](#documentation-map)

## Installation

Install the published package:

```bash
python -m pip install mc-datagen-py
```

For the recommended feature set, including SNBT parsing and binary NBT conversion, install the recommended extra:

```bash
python -m pip install 'mc-datagen-py[recommended]'
```

The recommended extra currently installs `nbtlib`. The core JSON generation, validation, ZIP packaging, and writing already-encoded NBT bytes do not require it. If you only need the core features, the base installation is sufficient.

## Quick start

The low-level API uses a `DatagenProject` to collect resources. Providers add resources to that project; calling `generate()` writes them.

```python
from mc_datagen_py import (
    DatagenProject,
    VanillaDatagen,
    Ingredient,
    ItemStack,
    ShapedRecipe,
)

project = DatagenProject("build/generated", namespace="example")
datagen = VanillaDatagen(project)

datagen.server.shaped_recipe(
    "example:iron_tool",
    ShapedRecipe(
        pattern=("III", " S ", " S "),
        key={
            "I": Ingredient(item="minecraft:iron_ingot"),
            "S": Ingredient(item="minecraft:stick"),
        },
        result=ItemStack("example:iron_tool"),
        category="equipment",
    ),
)

written_files = project.generate()
print(f"Wrote {len(written_files)} files")
```

The resulting recipe is written to:

```text
build/generated/
└── data/
    └── example/
        └── recipe/
            └── iron_tool.json
```

Generation is explicit. Constructing a resource does not write it immediately; `project.generate()` performs the filesystem writes.

## Choose an API level

MCDatagenPy provides three complementary layers:

1. **High-level pack facades** — `DataPack` and `ResourcePack` manage `pack.mcmeta`, generation, and ZIP packaging.
2. **Provider APIs** — `VanillaDatagen` and `NeoForgeDatagen` expose methods for specific resource types.
3. **Resource primitives** — `DatagenProject`, `Resource`, `TextResource`, and `BinaryResource` let you register lower-level files.

Use typed builders where they are helpful. Raw mappings remain available for codec fields and resource formats that do not have a dedicated Python class.

## Generating recipes

Typed recipe builders currently cover common crafting and processing recipes.

| Builder | Minecraft recipe family |
|---|---|
| `ShapedRecipe` | `minecraft:crafting_shaped` |
| `ShapelessRecipe` | `minecraft:crafting_shapeless` |
| `CookingRecipe` | Smelting, blasting, smoking, campfire cooking |
| `StonecuttingRecipe` | Stonecutting |
| `SmithingTransformRecipe` | Smithing transform |

`Ingredient` accepts an item, a tag, or alternatives. `ItemStack` represents recipe output.

```python
from mc_datagen_py import Ingredient, ItemStack, ShapelessRecipe

recipe = ShapelessRecipe(
    ingredients=(
        Ingredient(tag="minecraft:planks"),
        Ingredient(item="minecraft:stick"),
    ),
    result=ItemStack("example:handle"),
    category="misc",
)

datagen.server.shapeless_recipe("example:handle", recipe)
```

For a recipe family or field not covered by a typed builder, pass its JSON mapping to `datagen.server.recipe()`.

## Generating loot tables

Use `LootTable`, `LootPool`, and `LootEntry` for the main structure. A pool can contain basic entries, composite entries, conditions, functions, and number providers.

```python
from mc_datagen_py import (
    LootCondition,
    LootEntry,
    LootFunction,
    LootPool,
    LootTable,
    UniformNumber,
)

table = LootTable(
    table_type="minecraft:block",
    pools=(
        LootPool(
            entries=(
                LootEntry.item(
                    "minecraft:diamond",
                    conditions=(LootCondition.killed_by_player(),),
                ),
            ),
            rolls=UniformNumber(1, 2),
            functions=(LootFunction.set_count(UniformNumber(1, 3)),),
        ),
    ),
)

datagen.server.loot_table("example:blocks/ore", table)
```

Available loot entry builders include `item()`, `tag()`, `empty()`, `table()`, and `dynamic()`. `CompositeLootEntry` supports `alternatives`, `group`, and `sequence`.

Typed condition and function helpers cover common cases. The generic `LootCondition.of()` and `LootFunction.of()` constructors allow callers to express additional codec payloads. Raw JSON mappings can be mixed into typed structures.

Number providers include `ConstantNumber`, `UniformNumber`, `BinomialNumber`, `ScoreNumber`, `StorageNumber`, and `EnchantmentLevelNumber`.

## Generating advancements

`Advancement` and `AdvancementDisplay` describe the outer advancement document. `AdvancementCriterion`, `AdvancementTrigger`, and `AdvancementRewards` provide typed helpers for common structures.

```python
from mc_datagen_py import (
    Advancement,
    AdvancementCriterion,
    AdvancementRewards,
    AdvancementTrigger,
)

advancement = Advancement(
    criteria={
        "entered_world": AdvancementCriterion(AdvancementTrigger.tick()),
    },
    rewards=AdvancementRewards(experience=10),
)

datagen.server.advancement("example:entered_world", advancement)
```

Use `AdvancementTrigger.of("minecraft:trigger_name", ...)` for triggers or condition fields without a convenience constructor. Codec-specific condition payloads remain mappings so they can be expressed without embedding the entire game's schema in the package.

## Generating client assets

The client provider supports block and item models, language files, particle descriptions, sound definitions, atlases, fonts, raw binary assets, and pack metadata.

### Block and item models

`Model`, `ModelElement`, and `ModelFace` are typed helpers for model JSON.

```python
from mc_datagen_py import Model, ModelElement, ModelFace

model = Model(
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
)

datagen.client.model("example:block/stone", model)
```

For item models, set `item=True`:

```python
datagen.client.model(
    "example:item/tool",
    {"parent": "minecraft:item/generated",
     "textures": {"layer0": "example:item/tool"}},
    item=True,
)
```

**Blockstate generation is manual and variants-only.** Define every variant key and its model application yourself; weighted application arrays are supported. The API does not generate multipart blockstates or infer property combinations. See the [detailed blockstate guide](docs/blockstates.md) for the builder fields, validation rules, raw mapping support, output paths, and examples.

### Language files

```python
datagen.client.translations(
    "en_us",
    {
        "item.example.iron_tool": "Iron Tool",
        "block.example.machine": "Machine",
    },
)
```

### Other client resources

```python
datagen.client.particle(
    "example:spark",
    {"textures": ["example:spark"]},
)

datagen.client.atlas(
    "example:blocks",
    [{"type": "minecraft:directory", "source": "block", "prefix": "block/"}],
)

datagen.client.font(
    "example:default",
    [{"type": "minecraft:reference", "id": "minecraft:default"}],
)
```

Use `raw_asset(relative_path, content, namespace=...)` for binary files such as PNG textures, OGG audio, or other assets. The path is relative to the selected namespace's `assets/<namespace>/` directory.

## Generating sounds

`SoundDefinitions`, `SoundEvent`, and `SoundEntry` provide typed `sounds.json` construction.

```python
from mc_datagen_py import SoundDefinitions, SoundEntry, SoundEvent

sounds = SoundDefinitions({
    "machine.start": SoundEvent(
        sounds=(
            SoundEntry.file("example:machine/start", volume=0.8, pitch=1.1),
            SoundEntry.event("machine.loop"),
        ),
        subtitle="subtitles.example.machine_start",
    ),
})

datagen.client.sound_definitions(sounds)
```

Sound files themselves are added separately, for example with `datagen.client.raw_asset("sounds/machine/start.ogg", file_bytes)`. The provider writes `assets/<namespace>/sounds.json`.

## NBT and SNBT

The `recommended` extra installs `nbtlib`, enabling parsing SNBT and converting between SNBT and binary NBT. The helper functions are also exposed as static methods on `DevelopmentProvider`. Install it with `python -m pip install 'mc-datagen-py[recommended]'`.

```python
from mc_datagen_py import DataPack, DevelopmentProvider

pack = DataPack(
    "build/datapack",
    namespace="example",
    pack_format=48,
)

snbt = '{DataVersion: 3955, size: [I; 1, 1, 1], blocks: [], palette: []}'
pack.server.structure_snbt("example:tiny", snbt)
pack.generate()

DevelopmentProvider.convert_snbt_to_nbt("structure.snbt", "structure.nbt")
DevelopmentProvider.convert_nbt_to_snbt("structure.nbt", "roundtrip.snbt")
```

Defaults are gzip-compressed, big-endian NBT. The conversion helpers expose `gzipped` and `byteorder` options for other files. SNBT inputs must have a compound root tag. If you already have NBT bytes, use `datagen.server.structure(identifier, nbt_bytes)` without installing the recommended extra.

## Tags, functions, predicates, and modifiers

Server-side helpers include:

- `tag(registry, identifier, values, replace=False)` for supported vanilla tag registries.
- `function(identifier, body)` for `.mcfunction` files.
- `function_tag(identifier, values, replace=False)` for function tags.
- `predicate(identifier, data)` for predicate JSON.
- `item_modifier(identifier, data)` for item modifier JSON.
- `structure(identifier, nbt)` for pre-encoded structure template NBT.
- `structure_snbt(identifier, snbt, ...)` for SNBT-to-NBT structure generation.

The provider validates supported registry category names and safe resource paths. It does not run Minecraft's codec validation.

## NeoForge projects

`NeoForgeDatagen` combines the vanilla server and client providers with NeoForge-specific resource helpers.

### Existing mod resources

```python
from mc_datagen_py import NeoForgeDatagen

datagen = NeoForgeDatagen.for_mod_resources(
    "src/main/resources",
    modid="examplemod",
)

datagen.client.model(
    "examplemod:block/copper_part",
    {"parent": "minecraft:block/cube_all"},
)

datagen.neoforge.loot_modifier(
    "examplemod:bonus_drop",
    {"type": "examplemod:bonus_drop"},
)

datagen.generate()
```

For mod resources, NeoForge synthesizes pack metadata; MCDatagenPy does not create `pack.mcmeta` automatically.

### Standalone NeoForge datapack

```python
datagen = NeoForgeDatagen.for_datapack(
    "build/neoforge_datapack",
    namespace="example",
)

datagen.server.function("example:load", "say loaded")
datagen.neoforge.pack_metadata(
    pack_format=48,
    description="Example NeoForge datapack",
)
datagen.generate()
```

NeoForge helpers include loot modifiers, the global loot modifier ordering file, data maps, custom registry entries, and tags for custom registries. These APIs write resource files only. Java-side registration of custom registries, codecs, and loot modifier types remains the mod's responsibility.

## Standalone packs

Use `DataPack` or `ResourcePack` when you want the facade to manage `pack.mcmeta` and expose packaging.

```python
from mc_datagen_py import DataPack, ResourcePack

data = DataPack(
    "build/datapack",
    namespace="example",
    pack_format=48,
    description="Generated datapack",
)
data.server.function("example:load", "say loaded")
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

Pack-format numbers are supplied by the caller because they vary by Minecraft release and pack type. The ZIP archive contains the pack root files directly, not an extra enclosing directory. High-level packaging validates the generated pack before creating the archive and refuses to overwrite an existing destination.

The lower-level `DatagenProject` API is useful when you want to manage metadata yourself or combine providers.

## CLI: validation and packaging

The `mc-datagen-py` command validates and packages an existing pack directory. It does not generate resources from Python source; use the Python API for generation.

### Validate

```bash
mc-datagen-py validate ./build/datapack
mc-datagen-py validate ./build/resourcepack --type resourcepack
mc-datagen-py validate ./build/datapack --strict
mc-datagen-py validate ./build/datapack --format json
```

Pack type is inferred from `data/` or `assets/` when possible. If both directories exist, pass `--type`.

### Package

```bash
mc-datagen-py package ./build/datapack
mc-datagen-py package ./build/resourcepack --type resourcepack --output dist/resources.zip
mc-datagen-py package ./build/datapack --strict --overwrite
mc-datagen-py package ./build/datapack --no-validate
```

Packaging validates by default. It creates a ZIP containing the pack files at the archive root. Existing output files are not overwritten unless `--overwrite` is supplied. `--no-validate` disables the pre-packaging validation pass.

Use `mc-datagen-py --version` to print the package version and `mc-datagen-py --minecraft-version` to print both the Minecraft and project versions.

## Validation limitations

Validation is intentionally static and conservative. It checks pack structure and common local references, not the live Minecraft runtime.

The validator currently checks:

- Pack directory existence and pack type.
- `pack.mcmeta` JSON and basic metadata structure.
- Expected top-level `data/` or `assets/` directories.
- JSON syntax and UTF-8 decoding.
- Namespace directory names.
- Datapack tag entry structure and resource identifiers.
- Resource-pack model parent, texture, and model references for namespaces included in the pack.
- Resource-pack sound definition structure and local OGG file references.

Missing references in a namespace not included in the pack are not reported as missing: they may belong to Minecraft or another mod/resource pack. Missing references within the pack are warnings. Strict mode treats warnings as failures.

The validator does **not** load Minecraft registries, evaluate versioned codecs, check mod dependencies, inspect model rendering, or guarantee that a pack will load in-game. Use Minecraft/NeoForge itself for final runtime verification.

## Versioning

The package uses a six-part version convention: `MCver.Projectver`.

For example, `1.21.1.0.1.1` represents:

- Minecraft version: `1.21.1`
- Project version: `0.1.0`

The authoritative package version is the static `[project].version` field in `pyproject.toml`. Runtime version constants are derived from installed distribution metadata, and the validation workflow checks that the built package matches `pyproject.toml`. There is no separate `VERSION` file to keep synchronized. See [versioning and releases](docs/versioning.md) for the repository workflow.

## Development

Clone the repository and install its development dependencies:

```bash
git clone https://github.com/Footdablit2310/MCDatagenPy.git
cd MCDatagenPy
python -m pip install -e ".[dev]"
python -m pytest
```

The validation workflow runs on pushes and pull requests using Python 3.11, 3.12, and 3.13. Wheel building and PyPI publishing are manual workflows.

## Project scope

MCDatagenPy aims to be a small, maintainable Python-native resource generator. It deliberately does not attempt to reproduce every part of Minecraft's Java datagen pipeline.

**Included:** common recipes, loot tables, advancements, tags, functions, predicates, item modifiers, structure NBT files, manual variants-only blockstates, block/item models, translations, particles, sounds, atlases, fonts, NeoForge resource helpers, static validation, and ZIP packaging.

**Explicitly excluded:**

- Blockstate `multipart` generation and multipart condition builders.
- Biome datagen.
- World-generation datagen and worldgen builder APIs.
- Runtime registry discovery or Java-side codec execution.

These exclusions are intentional complexity limits, not unfinished features.

## Documentation map

- [API reference](docs/api.md) — providers, typed builders, and resource primitives.
- [Blockstate guide](docs/blockstates.md) — detailed manual variants-only blockstate API.
- [CLI reference](docs/cli.md) — validation and ZIP packaging commands.
- [Architecture](docs/architecture.md) — project lifecycle and package design.
- [Compatibility](docs/compatibility.md) — supported features and validation boundaries.
- [Versioning](docs/versioning.md) — version format and release process.
- [Minecraft Wiki format audit](docs/wiki-audit.md) — documented 1.21.1 schema comparisons and corrections.

## License

MCDatagenPy is distributed under the MIT License. See [LICENSE](LICENSE).
