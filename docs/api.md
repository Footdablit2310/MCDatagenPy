# API reference

This document describes the public Python API for Minecraft 1.21.1. All examples assume that the package is installed and that the caller has created a provider or pack facade.

## Project lifecycle

`DatagenProject(output, namespace=...)` collects resources.

- `add(resource)`: register one resource; duplicate paths raise `ValueError`.
- `extend(resources)`: register multiple resources.
- `resources`: immutable tuple view of registered resources.
- `validate()`: preflight resource paths and JSON serialization without writing.
- `generate()`: validate, write resources, and return output paths.

The project does not automatically clean the output directory. Files not registered during the current run are left untouched. Use a clean build directory when stale files would be misleading.

`DataPack` and `ResourcePack` wrap a project with pack metadata and convenience provider properties. Their `generate()` methods create the correct `pack.mcmeta`; `package(destination)` validates the pack and creates a ZIP without overwriting an existing archive. For custom workflows, `package_pack(source, destination, pack_type=...)` packages an existing directory.

## Provider groups

`VanillaDatagen(project)` exposes:

| Attribute | Purpose |
|---|---|
| `server` | Datapack data resources |
| `client` | Resource-pack assets |
| `development` | SNBT/NBT source conversion helpers |
| `reports` | Write caller-supplied JSON report snapshots |

### ServerDataProvider

| Method | Output |
|---|---|
| `recipe(id, data)` | `data/<ns>/recipe/<path>.json` |
| `shaped_recipe(id, recipe)` | Typed shaped recipe |
| `shapeless_recipe(id, recipe)` | Typed shapeless recipe |
| `cooking_recipe(id, recipe)` | Typed cooking recipe |
| `stonecutting_recipe(id, recipe)` | Typed stonecutting recipe |
| `smithing_transform_recipe(id, recipe)` | Typed smithing transform |
| `loot_table(id, data)` | `data/<ns>/loot_table/<path>.json` |
| `advancement(id, data)` | `data/<ns>/advancement/<path>.json` |
| `predicate(id, data)` | `data/<ns>/predicate/<path>.json` |
| `item_modifier(id, data)` | `data/<ns>/item_modifier/<path>.json`; accepts one modifier object or an array of modifier objects |
| `registry_entry(registry, id, data)` | Supported data-driven registry JSON |
| `tag(registry, id, values, replace=False)` | `data/<ns>/tags/<registry>/<path>.json` |
| `function(id, body)` | `data/<ns>/function/<path>.mcfunction` |
| `function_tag(id, values, replace=False)` | Function tag JSON |
| `structure(id, nbt)` | Binary `.nbt` structure template |
| `structure_snbt(id, snbt, ...)` | Compile SNBT and register a binary structure |
| `pack_metadata(...)` | Datapack `pack.mcmeta` |

Raw mappings are accepted for JSON resources. Typed recipe, loot-table, and advancement objects are serialized through their `to_json()` methods.

### ClientAssetProvider

| Method | Output |
|---|---|
| `blockstate(id, data)` | Manual variants-only blockstate JSON |
| `model(id, data, item=False)` | Block or item model JSON |
| `translations(locale, entries, namespace=None)` | Language JSON |
| `particle(id, data)` | Particle description JSON |
| `sound_definitions(definitions, namespace=None)` | Namespace `sounds.json` |
| `atlas(id, sources)` | Atlas JSON |
| `font(id, providers)` | Font JSON |
| `raw_asset(path, content, namespace=None)` | Binary asset |
| `pack_metadata(...)` | Resource-pack `pack.mcmeta` |

Blockstate generation is exposed through `blockstate(id, data)`. It accepts a `BlockState` builder or a raw mapping containing a non-empty `variants` object. Variant keys are authored verbatim; each value may be one model application or an array of weighted applications. `BlockStateVariant` is a convenience builder for `model`, `x`, `y`, `uvlock`, and `weight`. Raw application mappings remain available for other fields. Multipart output is deliberately unsupported.

## Typed builders

### Recipes

- `Ingredient(item=...)`, `Ingredient(tag=...)`, or `Ingredient(alternatives=(...))`.
- `ItemStack(item, count=1)`.
- `ShapedRecipe(pattern, key, result, category=None, show_notification=None)`.
- `ShapelessRecipe(ingredients, result, category=None)`.
- `CookingRecipe(ingredient, result, experience, cooking_time, method="smelting", category="misc")`.
- `StonecuttingRecipe(ingredient, result, group="")`.
- `SmithingTransformRecipe(template, base, addition, result)`.

Ingredients serialize using Minecraft's 1.21.1 ingredient forms: an item ID string, a tag string prefixed with `#`, or an array of alternative IDs. Item-stack results use `id`, optional `count`, and optional `components`. Cooking recipe results omit `count`, as required by the cooking recipe format. These builders perform basic structural checks; they do not execute the Minecraft recipe codec.

### Loot

- `LootEntry`: item, tag, empty, table, and dynamic entries.
- `CompositeLootEntry`: alternatives, group, and sequence entries.
- `LootPool`: entries, rolls, bonus rolls, conditions, and functions.
- `LootTable`: type, pools, optional random sequence, and functions.
- `LootCondition` and `LootFunction`: convenience constructors and generic `of()`.
- Number providers: constant, uniform, binomial, score, storage, and enchantment-level.

### Advancements

- `AdvancementDisplay`: icon, title, description, frame, background, and visibility flags.
- `Advancement`: criteria, parent, display, requirements, rewards, and telemetry flag.
- `AdvancementTrigger`: common trigger helpers and generic `of()`.
- `AdvancementCriterion`: named trigger criterion.
- `AdvancementRewards`: experience, loot, recipes, and function.

Trigger condition mappings are intentionally extensible.

### Blockstates

`BlockState(variants=...)` writes only the top-level `variants` object. The mapping must be non-empty, keys must be strings, and every value must be one model application or a non-empty sequence of weighted alternatives. The empty key is preserved as the default variant; all other keys are copied verbatim (for example, `facing=north,lit=true`). No block properties are inferred, normalized, or expanded.

`BlockStateVariant(model, x=0, y=0, uvlock=False, weight=1)` validates a non-empty model string, quarter-turn `x`/`y` rotations (`0`, `90`, `180`, `270`), boolean `uvlock`, and positive integer `weight`. Default-valued optional fields are omitted from its JSON. Raw application mappings are accepted as an escape hatch, but their inner fields are copied rather than schema-validated.

`datagen.client.blockstate(identifier, data)` accepts either a `BlockState` or a raw document mapping. Raw documents must have a non-empty `variants` mapping; a top-level `multipart` key is rejected. An identifier such as `example:machine` writes `assets/example/blockstates/machine.json`. A leading `block/` in the identifier path is stripped. See the [detailed blockstate guide](blockstates.md) for complete examples, type signatures, validation behavior, and scope boundaries.

### Models

- `ModelFace`: texture, UV coordinates, cull face, rotation, and tint index.
- `ModelElement`: cuboid coordinates, faces, optional rotation, shade, and light emission.
- `Model`: parent, textures, elements, display transforms, overrides, ambient occlusion, and GUI light.

The model builders cover common outer structures. Raw mappings can be used for less common or future fields.

### Sounds

- `SoundEntry.file(name, ...)` for sound files.
- `SoundEntry.event(name, ...)` for event references.
- `SoundEvent(sounds, subtitle=None, replace=None)`.
- `SoundDefinitions(events)`. Event keys are unqualified names (for example `machine.start`); the namespace comes from the containing `assets/<namespace>/sounds.json` file. The `sounds` array is optional for an event.

The sound builder writes definitions only. Add the referenced OGG files separately.

## NeoForge API

`NeoForgeDatagen.for_mod_resources(path, modid=...)` targets an existing mod resources directory. `NeoForgeDatagen.for_datapack(path, namespace=...)` targets a standalone datapack.

The `neoforge` provider exposes:

- `loot_modifier(id, data)`
- `global_loot_modifiers(entries, replace=False)`
- `data_map(map_id, registry_id, values, replace=False, remove=())`: writes the NeoForge `values` wrapper and optional removal list. The registry namespace directory is omitted for `minecraft` registries, as required by the NeoForge 1.21.1 layout.
- `registry_entry(registry_id, id, data)`
- `tag(registry_id, tag_id, values, replace=False)`
- `pack_metadata(...)`

These methods write resource files. They do not register Java classes, codecs, or custom registry implementations.

## Resource primitives

- `Resource(path, data)`: JSON resource.
- `TextResource(path, text)`: UTF-8 text resource.
- `BinaryResource(path, content)`: binary resource.
- `asset_resource(...)` and `data_resource(...)`: path-building helpers.
- `Identifier.parse(...)`: parse and normalize Minecraft resource locations.

All registered resource paths must be relative and must not escape the pack root.

## Development helpers

`DevelopmentProvider` exposes SNBT/NBT helpers: `write_snbt()`, `parse_snbt()`, `serialize_snbt()`, `read_nbt()`, `write_nbt()`, `convert_nbt_to_snbt()`, and `convert_snbt_to_nbt()`. The parsing and conversion helpers require `nbtlib`, which is included in the recommended installation extra. Install it with `python -m pip install 'mc-datagen-py[recommended]'`. A base installation remains sufficient for the low-level `write_snbt()` helper, which only writes source text and does not parse it, and for writing pre-encoded binary NBT resources.

## Reports

`datagen.reports.report(name, data)` writes caller-provided JSON to `reports/<name>.json`. It is a storage helper for exported snapshots, not a Minecraft runtime registry-inspection command.
