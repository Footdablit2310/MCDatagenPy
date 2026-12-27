from pathlib import Path

import pytest

from mc_datagen_py import (
    DatagenProject, Model, ModelElement, ModelFace, VanillaDatagen,
)


def test_typed_block_model_writes_expected_json(tmp_path):
    project = DatagenProject(tmp_path, namespace="example")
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
        ambientocclusion=True,
    )
    resource = VanillaDatagen(project).client.model("example:block/stone", model)
    assert resource.path == Path("assets/example/models/block/stone.json")
    assert resource.data["parent"] == "minecraft:block/block"
    assert resource.data["elements"][0]["from"] == [0, 0, 0]
    assert resource.data["elements"][0]["faces"]["north"]["texture"] == "#all"


def test_typed_item_model_uses_item_model_directory(tmp_path):
    project = DatagenProject(tmp_path, namespace="example")
    model = Model(
        parent="minecraft:item/generated",
        textures={"layer0": "example:item/tool"},
        gui_light="front",
    )
    resource = VanillaDatagen(project).client.model("example:item/tool", model, item=True)
    assert resource.path == Path("assets/example/models/item/tool.json")
    assert resource.data["gui_light"] == "front"


def test_typed_asset_builders_validate_shapes():
    with pytest.raises(ValueError, match="UV"):
        ModelFace("#texture", uv=(0, 0, 16))
    with pytest.raises(ValueError, match="rotation"):
        ModelFace("#texture", rotation=45)
    with pytest.raises(ValueError, match="three numbers"):
        ModelElement((0, 0), (16, 16, 16), {"north": ModelFace("#texture")})
    with pytest.raises(ValueError, match="at least one face"):
        ModelElement((0, 0, 0), (16, 16, 16), {})


def test_model_face_and_element_rotation_match_1_21_1_constraints():
    with pytest.raises(ValueError, match="cullface"):
        ModelFace("#texture", cullface="upward")
    with pytest.raises(ValueError, match="rotation angle"):
        ModelElement(
            (0, 0, 0),
            (16, 16, 16),
            {"north": ModelFace("#texture")},
            rotation={"origin": (8, 8, 8), "axis": "y", "angle": 60},
        )
    with pytest.raises(ValueError, match="rotation axis"):
        ModelElement(
            (0, 0, 0),
            (16, 16, 16),
            {"north": ModelFace("#texture")},
            rotation={"origin": (8, 8, 8), "axis": "w", "angle": 22.5},
        )


def test_manual_blockstate_variants_write_expected_json(tmp_path):
    from mc_datagen_py import BlockState, BlockStateVariant

    project = DatagenProject(tmp_path, namespace="example")
    state = BlockState({
        "": BlockStateVariant("example:block/machine"),
        "facing=north,lit=false": BlockStateVariant("example:block/machine_off", y=90, uvlock=True),
        "facing=south,lit=true": (
            BlockStateVariant("example:block/machine_on", weight=3),
            {"model": "example:block/machine_glow", "weight": 1},
        ),
    })
    resource = VanillaDatagen(project).client.blockstate("example:block/machine", state)
    assert resource.path == Path("assets/example/blockstates/machine.json")
    assert resource.data == {
        "variants": {
            "": {"model": "example:block/machine"},
            "facing=north,lit=false": {"model": "example:block/machine_off", "y": 90, "uvlock": True},
            "facing=south,lit=true": [
                {"model": "example:block/machine_on", "weight": 3},
                {"model": "example:block/machine_glow", "weight": 1},
            ],
        }
    }
    project.generate()


def test_manual_blockstate_accepts_raw_variant_mappings(tmp_path):
    project = DatagenProject(tmp_path, namespace="example")
    resource = VanillaDatagen(project).client.blockstate(
        "example:machine", {"variants": {"": {"model": "minecraft:block/cube_all", "x": 180}}}
    )
    assert resource.data["variants"][""]["x"] == 180


def test_manual_blockstate_rejects_multipart_and_malformed_variants(tmp_path):
    from mc_datagen_py import BlockState

    client = VanillaDatagen(DatagenProject(tmp_path, namespace="example")).client
    with pytest.raises(ValueError, match="Multipart"):
        client.blockstate("example:machine", {"variants": {"": {"model": "minecraft:block/cube_all"}}, "multipart": []})
    with pytest.raises(ValueError, match="non-empty"):
        client.blockstate("example:machine", {"variants": {}})
    with pytest.raises(ValueError, match="must not be empty"):
        BlockState({"": ()})


def test_blockstate_variant_validates_rotations_and_weights():
    from mc_datagen_py import BlockStateVariant
    with pytest.raises(ValueError, match="x rotation"):
        BlockStateVariant("example:block/test", x=45)
    with pytest.raises(ValueError, match="positive integer"):
        BlockStateVariant("example:block/test", weight=0)
