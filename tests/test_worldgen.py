from pathlib import Path

import pytest

from mc_datagen_py import (
    Biome, ConfiguredCarver, ConfiguredFeature, DatagenProject, NoiseSettings,
    PlacedFeature, Structure, StructureSet, VanillaDatagen,
)


def test_typed_configured_and_placed_features(tmp_path):
    project = DatagenProject(tmp_path, namespace="example")
    server = VanillaDatagen(project).server
    configured = server.configured_feature(
        "example:ore",
        ConfiguredFeature("minecraft:ore", {"size": 8, "discard_chance_on_air_exposure": 0.0}),
    )
    placed = server.placed_feature(
        "example:ore",
        PlacedFeature("example:ore", (
            {"type": "minecraft:count", "count": 12},
            {"type": "minecraft:in_square"},
            {"type": "minecraft:biome"},
        )),
    )
    assert configured.path == Path("data/example/worldgen/configured_feature/ore.json")
    assert configured.data["type"] == "minecraft:ore"
    assert placed.path == Path("data/example/worldgen/placed_feature/ore.json")
    assert placed.data["feature"] == "example:ore"
    assert len(placed.data["placement"]) == 3


def test_typed_carver_and_biome(tmp_path):
    project = DatagenProject(tmp_path, namespace="example")
    server = VanillaDatagen(project).server
    carver = server.configured_carver(
        "example:cave",
        ConfiguredCarver("minecraft:cave", {"probability": 0.2, "y": {"type": "minecraft:uniform", "min_inclusive": 0, "max_inclusive": 127}}),
    )
    biome_data = {
        "has_precipitation": True,
        "temperature": 0.8,
        "downfall": 0.4,
        "effects": {"sky_color": 7907327, "water_color": 4159204, "water_fog_color": 329011},
        "spawners": {},
        "spawn_costs": {},
        "carvers": {},
        "features": [],
    }
    biome = server.biome("example:temperate", Biome(biome_data))
    assert carver.path == Path("data/example/worldgen/configured_carver/cave.json")
    assert biome.path == Path("data/example/worldgen/biome/temperate.json")
    assert biome.data["temperature"] == 0.8


def test_typed_structure_set_and_structure(tmp_path):
    project = DatagenProject(tmp_path, namespace="example")
    server = VanillaDatagen(project).server
    structure = server.worldgen_structure(
        "example:ruin",
        Structure("minecraft:jigsaw", {"biomes": "#minecraft:has_structure/ruined_portal", "step": "surface_structures"}),
    )
    structure_set = server.structure_set(
        "example:ruins",
        StructureSet(
            structures=({"structure": "example:ruin", "weight": 1},),
            placement={"type": "minecraft:random_spread", "spacing": 32, "separation": 8, "salt": 12345},
        ),
    )
    assert structure.path == Path("data/example/worldgen/structure/ruin.json")
    assert structure.data["type"] == "minecraft:jigsaw"
    assert structure_set.path == Path("data/example/worldgen/structure_set/ruins.json")
    assert structure_set.data["structures"][0]["weight"] == 1


def test_noise_settings_and_binary_structure_keep_distinct_apis(tmp_path):
    project = DatagenProject(tmp_path, namespace="example")
    server = VanillaDatagen(project).server
    noise = server.noise_settings("example:noise", NoiseSettings({"sea_level": 63, "noise": {}}))
    binary = server.structure("example:template", b"NBT")
    assert noise.path == Path("data/example/worldgen/noise_settings/noise.json")
    assert binary.path == Path("data/example/structure/template.nbt")


def test_worldgen_builders_reject_invalid_shapes():
    with pytest.raises(ValueError, match="required fields"):
        Biome({"temperature": 0.5})
    with pytest.raises(ValueError, match="at least one structure"):
        StructureSet((), {"type": "minecraft:random_spread"})
    with pytest.raises(ValueError, match="positive integers"):
        StructureSet(({"structure": "example:ruin", "weight": 0},), {"type": "minecraft:random_spread"})
    with pytest.raises(TypeError, match="mappings"):
        PlacedFeature("example:ore", ("not-a-mapping",))
