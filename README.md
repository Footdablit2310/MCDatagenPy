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

### Typed advancements

`Advancement` and `AdvancementDisplay` provide typed outer structures and validate criterion requirements. Trigger conditions and rewards remain ordinary Minecraft JSON mappings so the API can cover vanilla triggers without freezing their full schema into Python classes.

### Raw JSON and binary resources

Typed builders are optional. Any supported JSON resource can still be emitted directly:

```python
datagen.server.loot_table("example:blocks/test", {
    "type": "minecraft:block",
    "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": "minecraft:diamond"}]}],
})
```

Binary assets and structure templates can be registered as bytes with `raw_asset()` and `structure()`.

## Scope and compatibility

The project is being implemented as a Python-native counterpart to vanilla datagen. The provider layer covers common 1.21.1 resource locations, but **full parity is not complete**.

- Recipe builders currently cover the common crafting, cooking, stonecutting, and smithing-transform families.
- Loot-table builders cover item, tag, empty, dynamic, and loot-table-reference entries, plus alternatives/group/sequence composites. Advanced typed condition/function builders remain to be implemented.
- Advancement authoring and complex registry entries currently accept raw JSON; comprehensive codec validation remains to be implemented.
- Binary structure output accepts already encoded NBT bytes; SNBT/NBT conversion is not yet included.
- Reports accept exported data and cannot introspect live vanilla or modded registries without a game-side export.
- Minecraft's versioned codecs and runtime registries are not embedded in this pure-Python package.

Provider APIs and validation will expand incrementally, with Minecraft 1.21.1 as the compatibility target.

## Development

```bash
python -m pip install -e ".[dev]"
python -m pytest
```

## License

MIT
