from __future__ import annotations

import pytest

from mc_datagen_py import (
    BinomialNumber, ConstantNumber, EnchantmentLevelNumber, LootCondition,
    LootEntry, LootFunction, LootPool, LootTable, ScoreNumber, StorageNumber,
    UniformNumber,
)


def test_number_providers_serialize_inside_loot_pool():
    pool = LootPool(
        entries=(LootEntry.item("minecraft:diamond"),),
        rolls=UniformNumber(1, 3),
        bonus_rolls=BinomialNumber(2, 0.5),
    )
    encoded = pool.to_json()
    assert encoded["rolls"] == {"type": "minecraft:uniform", "min": 1, "max": 3}
    assert encoded["bonus_rolls"] == {"type": "minecraft:binomial", "n": 2, "p": 0.5}
    assert ConstantNumber(4).to_json() == {"type": "minecraft:constant", "value": 4}
    assert ScoreNumber("this", "luck").to_json()["target"] == {"type": "context", "target": "this"}
    assert StorageNumber("example:data", "value").to_json() == {"type": "minecraft:storage", "storage": "example:data", "path": "value"}
    assert EnchantmentLevelNumber().to_json()["type"] == "minecraft:enchantment_level"


def test_conditions_can_be_attached_to_loot_entries_and_composed():
    condition = LootCondition.all_of(
        LootCondition.killed_by_player(),
        LootCondition.random_chance(0.25),
        LootCondition.survives_explosion(),
    )
    encoded = LootEntry.item("minecraft:diamond", conditions=(condition,)).to_json()
    assert encoded["conditions"][0]["condition"] == "minecraft:all_of"
    assert encoded["conditions"][0]["terms"][1] == {
        "condition": "minecraft:random_chance", "chance": 0.25
    }


def test_typed_functions_and_number_providers_serialize_through_table():
    function = LootFunction.set_count(
        UniformNumber(1, 4), add=True,
        conditions=(LootCondition.killed_by_player(),),
    )
    table = LootTable(
        "minecraft:entity",
        pools=(LootPool(
            entries=(LootEntry.item("minecraft:emerald"),),
            functions=(function, LootFunction.explosion_decay()),
        ),),
        functions=(LootFunction.set_components(
            {"minecraft:custom_name": '{"text":"Bonus"}'}
        ),),
    )
    encoded = table.to_json()
    assert encoded["pools"][0]["functions"][0]["function"] == "minecraft:set_count"
    assert encoded["pools"][0]["functions"][0]["count"]["type"] == "minecraft:uniform"
    assert encoded["functions"][0]["components"]["minecraft:custom_name"] == '{"text":"Bonus"}'


def test_loot_component_validation():
    with pytest.raises(ValueError, match="between 0 and 1"):
        LootCondition.random_chance(2)
    with pytest.raises(ValueError, match="minimum cannot exceed"):
        UniformNumber(3, 1)
    with pytest.raises(ValueError, match="exactly one"):
        LootFunction.copy_components("this")
    with pytest.raises(ValueError, match="at least one"):
        LootCondition.all_of()


def test_loot_table_entry_uses_value_field_in_1_21_1():
    encoded = LootEntry.table("example:bonus").to_json()
    assert encoded == {"type": "minecraft:loot_table", "value": "example:bonus"}
