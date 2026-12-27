# Minecraft 1.21.1 format audit

This document records the format-level comparison used when reviewing MCDatagenPy's serializers. The target is **Java Edition 1.21.1**, not the latest Minecraft release.

The Minecraft Wiki is the primary reference for vanilla resource formats. NeoForge-specific paths and data structures are checked against the versioned NeoForge 1.21.1 documentation.

This is a documentation-based audit. It does not execute Minecraft's codecs, prove that every raw mapping is valid, or replace a runtime pack-load test.

## Recipes

Reference: [Recipe (Java Edition)](https://minecraft.wiki/w/Recipe_%28Java_Edition%29).

The typed builders use the 1.21.1 recipe forms:

- Ingredients serialize as an item ID string, a tag string prefixed with `#`, or a list of alternative IDs.
- Crafting, stonecutting, and smithing-transform results use item-stack objects with `id`, optional `count`, and optional `components`.
- Cooking results use an item-stack object with `id` and optional `components`; they do not carry a `count` field.
- Recipe type identifiers use the 1.21.1 names, including `minecraft:smithing_transform`.
- Crafting patterns are limited to the 3×3 grid, and shapeless recipes accept one to nine ingredients.

The typed API intentionally covers common recipe families rather than every specialized recipe serializer. Use raw JSON mappings for recipe types without a dedicated builder.

## Loot tables and number providers

References: [Loot table](https://minecraft.wiki/w/Loot_table), [Loot functions](https://minecraft.wiki/w/Loot_function), and [Number provider](https://minecraft.wiki/w/Number_provider).

The audit covers the common loot-table outer structure, pool and entry fields, conditions, functions, and number providers.

Specific 1.21.1 compatibility details checked:

- A nested `minecraft:loot_table` entry references its table through `value`, not the pre-1.20.5 `name` field.
- A score number provider's `target` is a target object. A context target is serialized as `{"type":"context","target":"this"}`.
- A storage number provider uses `storage` and `path`.
- The 1.21.1 enchantment-level number provider uses `amount`; newer number-provider registry changes are outside this target.

Typed convenience builders cover common conditions and functions. Their presence does not mean every codec-specific payload is validated; callers can still use raw mappings.

## Advancements

Reference: [Advancement JSON format](https://minecraft.wiki/w/Advancement/JSON_format).

The audit covers the advancement root, display, criteria, requirements, rewards, and the convenience triggers implemented by the package.

Specific details checked:

- The `minecraft:location` trigger uses a `player.location` predicate.
- The `minecraft:item_used_on_block` trigger uses the `location` list of predicates; it is distinct from `minecraft:default_block_use`.
- The `minecraft:consume_item` trigger uses an item predicate under `conditions.item`.
- Empty requirement sublists are permitted by the documented format.

Trigger condition payloads remain extensible mappings because each trigger has its own schema.

## Tags, functions, predicates, and item modifiers

References: [Data pack](https://minecraft.wiki/w/Data_pack), [Function](https://minecraft.wiki/w/Function_%28Java_Edition%29), [Function tag](https://minecraft.wiki/w/Function_tag_%28Java_Edition%29), [Tag](https://minecraft.wiki/w/Tag_%28Java_Edition%29), [Predicate](https://minecraft.wiki/w/Predicate), and [Item modifier](https://minecraft.wiki/w/Loot_function).

The 1.21.1 data-pack directory names are singular: `function`, `loot_table`, `item_modifier`, `predicate`, `recipe`, and `tags/<registry>`. Function tags use `tags/function`. Data-driven registry entries include `dimension_type`, `trim_material`, and `trim_pattern`, in addition to the other supported 1.21.1 registries.

Vanilla tag registries supported by the helper include `banner_pattern`, `block`, `damage_type`, `enchantment`, `entity_type`, `fluid`, `function`, `game_event`, `item`, `painting_variant`, `point_of_interest_type`, `trim_material`, and `trim_pattern`. The `instrument` registry is excluded because it was introduced in 1.21.2. World-generation tag APIs remain excluded with worldgen.

Item modifier files may contain either one modifier object or an array of modifier objects. The resource layer now supports both JSON object and array roots. Predicates are passed as raw JSON objects so their version-specific condition payloads remain caller-controlled.

Function resources are UTF-8 `.mcfunction` files. Function tag resources use the standard `replace` and `values` structure.

## Block and item models

Reference: [Model](https://minecraft.wiki/w/Model).

The typed model helpers cover the 1.21.1 outer model format, including parents, textures, elements, faces, display transforms, overrides, ambient occlusion, and GUI lighting.

The typed checks include:

- Element coordinates within the documented `-16..32` range.
- Valid face names and cull-face directions.
- Face texture rotation in `0`, `90`, `180`, or `270` degrees.
- Element rotation axes and the 1.21.1 angle choices.
- Element light emission from `0` through `15`.

Blockstate JSON is generated separately through the manual variants-only API. The caller must provide every variant key and model application; property inference and multipart generation are not supported.

## Blockstate variants

Reference: [Block states](https://minecraft.wiki/w/Block_states) and [Blockstate](https://minecraft.wiki/w/Blockstate).

The blockstate generator targets the 1.21.1 `variants` form. It preserves caller-supplied variant keys and supports one model application or an array of weighted alternatives per key. `BlockStateVariant` exposes `model`, `x`, `y`, `uvlock`, and `weight`; its rotation values are restricted to quarter turns and weights must be positive integers.

Generation is intentionally manual: the library does not discover block properties, enumerate legal states, expand property combinations, or infer default entries. Multipart definitions are rejected by the provider. Raw mappings are supported for forward compatibility, but their application fields are passed through rather than validated against Mojang's codec.

The static pack validator may inspect model references in existing blockstate files, including multipart structures already present in packs. That validation capability does not mean the generator supports emitting multipart output.

## Sounds

Reference: [sounds.json](https://minecraft.wiki/w/Sounds.json).

The sound builder and static validator account for the following documented rules:

- Event keys are unqualified names; the namespace comes from the containing `assets/<namespace>/sounds.json` file.
- A sound event's `sounds` array is optional.
- Sound entry types are `file` and `event`.
- Volume and pitch must be positive.
- Weight and attenuation distance must be positive 32-bit integers.
- `stream`, `preload`, and event-level `replace` are booleans.
- Sound file references resolve relative to the namespace's `sounds/` directory; event references are not treated as OGG files.

The static validator checks syntax and selected local file references. It does not prove that referenced sound events are registered by a consuming mod.

## Pack metadata

Reference: [pack.mcmeta](https://minecraft.wiki/w/Pack.mcmeta).

The package targets the 1.21–1.21.1 pack formats:

- Data pack format: `48`.
- Resource pack format: `34`.

Pack-format values are caller-supplied rather than silently inferred. `supported_formats` is emitted when supplied. Newer `min_format`/`max_format` metadata conventions are not substituted into this 1.21.1 target.

## NeoForge 1.21.1 resources

References: [NeoForge 1.21.1 Data Maps](https://docs.neoforged.net/docs/1.21.1/resources/server/datamaps/) and [NeoForge 1.21.1 Registries](https://docs.neoforged.net/docs/1.21.1/concepts/registries/).

The NeoForge helpers are path and JSON-resource writers, not Java-side registry or codec registration.

The data-map helper follows the documented path:

`data/<map-namespace>/data_maps/<registry-namespace>/<registry-path>/<map-path>.json`

The registry namespace directory is omitted for the `minecraft` namespace. The JSON payload wraps caller entries in `values`, with optional `replace` and `remove` fields.

## Known limits

This audit is deliberately narrower than complete game validation:

- The package does not embed Mojang's codecs or runtime registries.
- Raw mappings can contain unsupported fields or malformed codec payloads.
- Modded registry entries, loot modifiers, and data maps depend on the consuming mod's registered codecs and runtime setup.
- A successful MCDatagenPy static validation pass is not proof that Minecraft or NeoForge will load every resource.
- Minecraft Wiki pages can describe newer releases. The audit uses their documented format history and 1.21.1-specific changes; do not copy later-version changes into this target without a separate version update.

When the target Minecraft version changes, repeat this audit before changing the package's version declaration or serializer behavior.
