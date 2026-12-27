# Compatibility and feature boundaries

## Target

The implementation targets Minecraft 1.21.1 and Python 3.11 or newer. Resource formats and registry paths are version-sensitive; do not assume that generated files are valid for another Minecraft release without checking that release's format changes.

## Supported generation areas

- Common crafting, cooking, stonecutting, and smithing-transform recipes.
- Loot tables, common entry types, composite entries, conditions, functions, and number providers.
- Advancement outer structures, common triggers, criteria, display, and rewards.
- Manual, variants-only blockstate JSON.
- Block and item model JSON.
- Language, particle, sound definition, atlas, font, and raw binary assets.
- Datapack tags, functions, predicates, item modifiers, and binary structure templates.
- NeoForge loot modifiers, data maps, custom registry entries, and custom registry tags.
- Pack metadata and ZIP packaging.

## Explicit exclusions

The following are intentionally not implemented:

- Blockstate multipart definitions and multipart condition builders.
- Biome datagen.
- World-generation datagen, including biome/configured-feature/placed-feature/carver/structure/noise builders and worldgen registry helpers.

These exclusions are deliberate scope controls. Manual blockstate variants are supported; multipart generation remains excluded. These exclusions should not be reintroduced as unfinished TODOs.

## Static validation boundary

The validator checks directory structure, JSON syntax, namespace naming, tag entry structure, and selected local model/texture/sound references. It does not implement Mojang's data codecs.

A successful static validation result means that the checked files passed the implemented checks. It is not a guarantee that Minecraft or NeoForge will accept the pack at runtime.

## NeoForge boundary

NeoForge provider methods write files to the expected resource paths. They cannot register Java classes, custom codecs, event listeners, or runtime registry entries. Those parts belong in the consuming mod.


## Format audit

The implemented serializers have a separate [Minecraft 1.21.1 wiki-based format audit](wiki-audit.md). It records the documented field shapes checked for recipes, loot tables, advancements, models, sounds, pack metadata, and NeoForge data maps, together with the limits of documentation-only verification.
