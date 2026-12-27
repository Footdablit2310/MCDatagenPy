from pathlib import Path

import pytest

from mc_datagen_py import DatagenProject, Identifier, data_resource


def test_identifier_parses_explicit_and_default_namespace():
    assert str(Identifier.parse("example:blocks/test")) == "example:blocks/test"
    assert str(Identifier.parse("blocks/test", default_namespace="example")) == "example:blocks/test"


@pytest.mark.parametrize("value", ["", ":path", "namespace:", "bad namespace:path", "a:b:c", "a:../secret"])
def test_identifier_rejects_invalid_values(value):
    with pytest.raises(ValueError):
        Identifier.parse(value)


def test_data_resource_uses_datapack_layout():
    resource = data_resource(
        "example:test",
        "recipe",
        {"type": "minecraft:crafting_shapeless"},
        default_namespace="fallback",
    )
    assert resource.path == Path("data/example/recipe/test.json")


def test_project_writes_registered_resources(tmp_path):
    project = DatagenProject(tmp_path, namespace="example")
    resource = data_resource(
        "example:test",
        "recipe",
        {"type": "minecraft:crafting_shapeless"},
        default_namespace=project.namespace,
    )

    project.add(resource)
    written = project.generate()

    assert written == (tmp_path / "data/example/recipe/test.json",)
    assert written[0].is_file()
    assert '"type": "minecraft:crafting_shapeless"' in written[0].read_text(encoding="utf-8")


def test_project_rejects_duplicate_resource_paths(tmp_path):
    project = DatagenProject(tmp_path, namespace="example")
    resource = data_resource(
        "example:test", "recipe", {}, default_namespace=project.namespace
    )
    project.add(resource)

    with pytest.raises(ValueError, match="same path"):
        project.add(resource)


from mc_datagen_py import VanillaDatagen, TextResource


def test_vanilla_recipe_and_tag_providers(tmp_path):
    project = DatagenProject(tmp_path, namespace="example")
    datagen = VanillaDatagen(project)

    recipe = datagen.server.recipe(
        "example:ingots/test",
        {"type": "minecraft:crafting_shapeless", "ingredients": [], "result": {"id": "minecraft:stone"}},
    )
    tag = datagen.server.tag("item", "example:materials/test", ["minecraft:iron_ingot"])
    function = datagen.server.function("example:hello", "say hello")

    assert recipe.path == Path("data/example/recipe/ingots/test.json")
    assert tag.path == Path("data/example/tags/item/materials/test.json")
    assert isinstance(function, TextResource)
    outputs = project.generate()
    assert len(outputs) == 3
    assert (tmp_path / "data/example/function/hello.mcfunction").read_text() == "say hello\n"


def test_vanilla_client_providers(tmp_path):
    project = DatagenProject(tmp_path, namespace="example")
    datagen = VanillaDatagen(project)
    model = datagen.client.model(
        "example:block/test", {"parent": "minecraft:block/cube_all"}
    )
    language = datagen.client.translations("en_us", {"block.example.test": "Test"})
    assert model.path == Path("assets/example/models/block/test.json")
    assert language.path == Path("assets/example/lang/en_us.json")


def test_unknown_data_registry_is_rejected(tmp_path):
    project = DatagenProject(tmp_path, namespace="example")
    datagen = VanillaDatagen(project)
    with pytest.raises(ValueError, match="Unsupported 1.21.1"):
        datagen.server.registry_entry("not_a_registry", "example:test", {})


def test_pack_metadata_and_binary_resources(tmp_path):
    project = DatagenProject(tmp_path, namespace="example")
    datagen = VanillaDatagen(project)
    metadata = datagen.client.pack_metadata(pack_format=34, description="Example pack")
    texture = datagen.client.raw_asset("textures/block/test.png", b"PNGDATA")
    structure = datagen.server.structure("example:test", b"NBTDATA")

    assert metadata.path == Path("pack.mcmeta")
    assert texture.path == Path("assets/example/textures/block/test.png")
    assert structure.path == Path("data/example/structure/test.nbt")
    project.generate()
    assert (tmp_path / "assets/example/textures/block/test.png").read_bytes() == b"PNGDATA"
    assert (tmp_path / "data/example/structure/test.nbt").read_bytes() == b"NBTDATA"


from mc_datagen_py import (
    CookingRecipe, Ingredient, ItemStack, ShapedRecipe, ShapelessRecipe,
    SmithingTransformRecipe, StonecuttingRecipe,
)


def test_typed_shaped_recipe_serialization(tmp_path):
    recipe = ShapedRecipe(
        pattern=("III", " S ", " S "),
        key={"I": Ingredient(tag="minecraft:iron_ingots"), "S": "minecraft:stick"},
        result=ItemStack("example:tool", 1),
        category="equipment",
    )
    project = DatagenProject(tmp_path, namespace="example")
    resource = VanillaDatagen(project).server.recipe("example:tool", recipe)
    assert resource.data["type"] == "minecraft:crafting_shaped"
    assert resource.data["key"]["I"] == "#minecraft:iron_ingots"
    assert resource.data["result"] == {"id": "example:tool"}
    project.generate()


def test_typed_recipe_families():
    assert ShapelessRecipe(("minecraft:iron_ingot",), ItemStack("minecraft:iron_nugget", 9)).to_json()["result"]["count"] == 9
    assert CookingRecipe("minecraft:raw_iron", ItemStack("minecraft:iron_ingot"), 0.7, 200).to_json()["type"] == "minecraft:smelting"
    assert CookingRecipe("minecraft:raw_iron", ItemStack("minecraft:iron_ingot"), 0.7, 100, method="blasting").to_json()["type"] == "minecraft:blasting"
    assert StonecuttingRecipe("minecraft:stone", ItemStack("minecraft:stone_slab", 2)).to_json()["result"] == {"id": "minecraft:stone_slab", "count": 2}
    smithing = SmithingTransformRecipe("minecraft:netherite_upgrade_smithing_template", "minecraft:diamond_sword", "minecraft:netherite_ingot", ItemStack("minecraft:netherite_sword"))
    assert smithing.to_json()["type"] == "minecraft:smithing_transform"


@pytest.mark.parametrize("pattern", [(), ("",), ("IIII",), ("II", "I")])
def test_shaped_recipe_rejects_invalid_patterns(pattern):
    with pytest.raises(ValueError):
        ShapedRecipe(pattern, {"I": "minecraft:iron_ingot"}, ItemStack("minecraft:iron_block"))


def test_recipe_serialization_matches_1_21_1_item_and_ingredient_formats():
    shaped = ShapedRecipe(
        ("AB",),
        {"A": Ingredient(item="minecraft:iron_ingot"), "B": Ingredient(tag="minecraft:planks")},
        ItemStack("example:tool", components={"minecraft:custom_name": {"text": "Tool"}}),
    ).to_json()
    assert shaped["key"] == {"A": "minecraft:iron_ingot", "B": "#minecraft:planks"}
    assert shaped["result"] == {
        "id": "example:tool",
        "components": {"minecraft:custom_name": {"text": "Tool"}},
    }

    cooking = CookingRecipe(
        "minecraft:raw_iron",
        ItemStack("minecraft:iron_ingot"),
        0.7,
        200,
    ).to_json()
    assert cooking["ingredient"] == "minecraft:raw_iron"
    assert cooking["result"] == {"id": "minecraft:iron_ingot"}
    assert "count" not in cooking["result"]

    stonecutting = StonecuttingRecipe(
        "minecraft:stone", ItemStack("minecraft:stone_slab", 2)
    ).to_json()
    assert stonecutting["result"] == {"id": "minecraft:stone_slab", "count": 2}


def test_ingredient_requires_exactly_one_kind():
    with pytest.raises(ValueError):
        Ingredient()
    with pytest.raises(ValueError):
        Ingredient(item="minecraft:stone", tag="minecraft:logs")


from mc_datagen_py import LootEntry, LootPool, LootTable


def test_typed_loot_table_provider(tmp_path):
    loot = LootTable(
        "minecraft:block",
        pools=(LootPool(
            entries=(LootEntry.item("minecraft:diamond", weight=2),
                     LootEntry.empty(weight=1)),
            rolls=1,
        ),),
    )
    project = DatagenProject(tmp_path, namespace="example")
    resource = VanillaDatagen(project).server.loot_table("example:blocks/test", loot)
    assert resource.data["type"] == "minecraft:block"
    assert resource.data["pools"][0]["entries"][0]["name"] == "minecraft:diamond"
    project.generate()


def test_loot_table_rejects_empty_pools():
    with pytest.raises(ValueError, match="at least one pool"):
        LootTable("minecraft:block", pools=())


def test_loot_pool_rejects_empty_entries():
    with pytest.raises(ValueError, match="at least one entry"):
        LootPool(entries=())


from mc_datagen_py import Advancement, AdvancementDisplay


def test_typed_advancement_provider(tmp_path):
    advancement = Advancement(
        criteria={
            "has_diamond": {
                "trigger": "minecraft:inventory_changed",
                "conditions": {"items": [{"items": "minecraft:diamond"}]},
            }
        },
        display=AdvancementDisplay(
            icon=ItemStack("minecraft:diamond"),
            title={"text": "Shiny"},
            description={"text": "Find a diamond"},
            frame="goal",
        ),
        rewards={"experience": 10},
    )
    project = DatagenProject(tmp_path, namespace="example")
    resource = VanillaDatagen(project).server.advancement("example:shiny", advancement)
    assert resource.data["criteria"]["has_diamond"]["trigger"] == "minecraft:inventory_changed"
    assert resource.data["display"]["icon"] == {"id": "minecraft:diamond"}
    project.generate()


def test_advancement_validates_requirements():
    with pytest.raises(ValueError, match="unknown criteria"):
        Advancement(
            criteria={"first": {"trigger": "minecraft:tick"}},
            requirements=(("missing",),),
        )


def test_advancement_requires_criteria():
    with pytest.raises(ValueError, match="at least one criterion"):
        Advancement(criteria={})


from mc_datagen_py import CompositeLootEntry


def test_composite_loot_entries():
    entry = CompositeLootEntry(
        "alternatives",
        children=(LootEntry.item("minecraft:diamond"), LootEntry.empty()),
    )
    encoded = entry.to_json()
    assert encoded["type"] == "minecraft:alternatives"
    assert len(encoded["children"]) == 2
    assert LootEntry.table("example:bonus").to_json()["type"] == "minecraft:loot_table"
    assert LootEntry.dynamic("minecraft:contents").to_json()["type"] == "minecraft:dynamic"


def test_composite_loot_entry_requires_children():
    with pytest.raises(ValueError, match="child entries"):
        CompositeLootEntry("sequence", children=())


from mc_datagen_py import NeoForgeDatagen, NeoForgeDataProvider


def test_neoforge_loot_modifier_path(tmp_path):
    project = DatagenProject(tmp_path, namespace="examplemod")
    modifier = NeoForgeDataProvider(project).loot_modifier(
        "examplemod:extra_drop",
        {"type": "examplemod:extra_drop", "conditions": []},
    )
    assert modifier.path == Path("data/examplemod/loot_modifiers/extra_drop.json")


def test_neoforge_global_loot_modifier_index(tmp_path):
    project = DatagenProject(tmp_path, namespace="examplemod")
    resource = NeoForgeDataProvider(project).global_loot_modifiers(
        ["examplemod:extra_drop", "othermod:another_drop"]
    )
    assert resource.path == Path("data/neoforge/loot_modifiers/global_loot_modifiers.json")
    assert resource.data["entries"] == ["examplemod:extra_drop", "othermod:another_drop"]


def test_neoforge_data_map_and_custom_registry_paths(tmp_path):
    project = DatagenProject(tmp_path, namespace="examplemod")
    neoforge = NeoForgeDataProvider(project)
    data_map = neoforge.data_map(
        "examplemod:burn_time",
        "minecraft:item",
        {"examplemod:wooden_part": {"burn_time": 300}},
    )
    custom = neoforge.registry_entry(
        "othermod:custom_registry", "examplemod:entry",
        {"value": "custom"},
    )
    assert data_map.path == Path("data/examplemod/data_maps/item/burn_time.json")
    assert data_map.data == {
        "values": {"examplemod:wooden_part": {"burn_time": 300}}
    }
    assert custom.path == Path("data/examplemod/othermod/custom_registry/entry.json")
    vanilla_tag = neoforge.tag("minecraft:item", "examplemod:materials", ["minecraft:iron_ingot"])
    custom_tag = neoforge.tag("othermod:custom_registry", "examplemod:custom", ["othermod:value"])
    assert vanilla_tag.path == Path("data/examplemod/tags/item/materials.json")
    assert custom_tag.path == Path("data/examplemod/tags/othermod/custom_registry/custom.json")


def test_neoforge_mod_resources_support_multiple_asset_namespaces(tmp_path):
    project = DatagenProject(tmp_path / "src/main/resources", namespace="examplemod")
    datagen = NeoForgeDatagen(project)
    own = datagen.client.model("examplemod:part", {"parent": "minecraft:block/cube_all"})
    dependency = datagen.client.model("othermod:part", {"parent": "minecraft:block/cube_all"})
    texture = datagen.client.raw_asset("textures/block/part.png", b"png")
    assert own.path == Path("assets/examplemod/models/block/part.json")
    assert dependency.path == Path("assets/othermod/models/block/part.json")
    assert texture.path == Path("assets/examplemod/textures/block/part.png")


def test_neoforge_datapack_metadata(tmp_path):
    project = DatagenProject(tmp_path, namespace="examplemod")
    resource = NeoForgeDataProvider(project).pack_metadata(
        pack_format=48, description="Example datapack"
    )
    assert resource.path == Path("pack.mcmeta")
    assert '"pack_format": 48' in resource.text


def test_neoforge_mod_factory_does_not_add_metadata_automatically(tmp_path):
    datagen = NeoForgeDatagen.for_mod_resources(tmp_path / "src/main/resources", modid="examplemod")
    datagen.server.function("examplemod:load", "say loaded")
    outputs = datagen.generate()
    assert len(outputs) == 1
    assert (tmp_path / "src/main/resources/data/examplemod/function/load.mcfunction").exists()


def test_model_identifiers_accept_logical_block_and_item_prefixes(tmp_path):
    project = DatagenProject(tmp_path, namespace="examplemod")
    datagen = NeoForgeDatagen(project)
    block = datagen.client.model(
        "examplemod:block/part", {"parent": "minecraft:block/cube_all"}
    )
    item = datagen.client.model(
        "examplemod:item/tool", {"parent": "minecraft:item/generated"}, item=True
    )
    assert block.path == Path("assets/examplemod/models/block/part.json")
    assert item.path == Path("assets/examplemod/models/item/tool.json")


def test_recipe_ingredient_accepts_minecraft_tag_shorthand():
    assert Ingredient.of("#minecraft:planks").to_json() == "#minecraft:planks"
    assert Ingredient.of("minecraft:iron_ingot").to_json() == "minecraft:iron_ingot"


@pytest.mark.parametrize(
    "registry",
    ["banner_pattern", "block", "damage_type", "enchantment", "entity_type",
     "fluid", "function", "game_event", "instrument", "item", "painting_variant"],
)
def test_all_vanilla_1_21_1_tag_registry_types_are_supported(tmp_path, registry):
    project = DatagenProject(tmp_path, namespace="example")
    resource = VanillaDatagen(project).server.tag(
        registry, "example:test", ["minecraft:stone"]
    )
    assert resource.path == Path(f"data/example/tags/{registry}/test.json")


def test_item_modifier_accepts_array_root_from_minecraft_format(tmp_path):
    project = DatagenProject(tmp_path, namespace="example")
    modifier = VanillaDatagen(project).server.item_modifier(
        "example:chain",
        [
            {"function": "minecraft:set_count", "count": 2},
            {"function": "minecraft:explosion_decay"},
        ],
    )
    assert modifier.path == Path("data/example/item_modifier/chain.json")
    assert modifier.data == [
        {"function": "minecraft:set_count", "count": 2},
        {"function": "minecraft:explosion_decay"},
    ]


def test_function_tag_uses_singular_vanilla_path(tmp_path):
    project = DatagenProject(tmp_path, namespace="example")
    resource = VanillaDatagen(project).server.function_tag(
        "example:load", ["example:setup"]
    )
    assert resource.path == Path("data/example/tags/function/load.json")
    assert resource.data == {"replace": False, "values": ["example:setup"]}


@pytest.mark.parametrize("registry", ["trim_material", "trim_pattern"])
def test_armor_trim_registry_paths_are_supported(tmp_path, registry):
    project = DatagenProject(tmp_path, namespace="example")
    resource = VanillaDatagen(project).server.registry_entry(
        registry, "example:test", {"example": True}
    )
    assert resource.path == Path(f"data/example/{registry}/test.json")


@pytest.mark.parametrize("registry", ["trim_material", "trim_pattern"])
def test_armor_trim_tag_registry_paths_are_supported(tmp_path, registry):
    project = DatagenProject(tmp_path, namespace="example")
    resource = VanillaDatagen(project).server.tag(
        registry, "example:test", ["minecraft:example"]
    )
    assert resource.path == Path(f"data/example/tags/{registry}/test.json")


def test_instrument_is_not_a_1_21_1_tag_registry(tmp_path):
    project = DatagenProject(tmp_path, namespace="example")
    with pytest.raises(ValueError, match="Unsupported 1.21.1 tag registry"):
        VanillaDatagen(project).server.tag("instrument", "example:test", [])


def test_dimension_type_registry_is_supported(tmp_path):
    project = DatagenProject(tmp_path, namespace="example")
    resource = VanillaDatagen(project).server.registry_entry(
        "dimension_type", "example:test", {"ultrawarm": False}
    )
    assert resource.path == Path("data/example/dimension_type/test.json")


def test_pack_metadata_rejects_boolean_format_numbers(tmp_path):
    project = DatagenProject(tmp_path, namespace="example")
    with pytest.raises(ValueError, match="positive integer"):
        VanillaDatagen(project).server.pack_metadata(
            pack_format=True, description="invalid"
        )


def test_dimension_type_is_a_supported_1_21_1_registry(tmp_path):
    project = DatagenProject(tmp_path, namespace="example")
    resource = VanillaDatagen(project).server.registry_entry(
        "dimension_type", "example:custom", {"ultrawarm": False}
    )
    assert resource.path == Path("data/example/dimension_type/custom.json")
