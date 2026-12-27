from mc_datagen_py import (
    Advancement, AdvancementCriterion, AdvancementRewards, AdvancementTrigger,
)


def test_typed_advancement_triggers_and_criteria_serialize():
    criterion = AdvancementCriterion(
        AdvancementTrigger.inventory_changed(
            items=({"items": ["minecraft:diamond"]},),
        )
    )
    assert criterion.to_json() == {
        "trigger": "minecraft:inventory_changed",
        "conditions": {"items": [{"items": ["minecraft:diamond"]}]},
    }
    assert AdvancementCriterion(AdvancementTrigger.tick()).to_json() == {
        "trigger": "minecraft:tick"
    }
    assert AdvancementTrigger.consume_item("minecraft:apple").to_json() == {
        "trigger": "minecraft:consume_item",
        "conditions": {"item": {"items": ["minecraft:apple"]}},
    }


def test_advancement_rewards_serialize_and_integrate():
    rewards = AdvancementRewards(
        experience=25,
        loot=("example:bonus",),
        recipes=("example:tool",),
        function="example:reward",
    )
    advancement = Advancement(
        criteria={"crafted": AdvancementCriterion.recipe_crafted("example:tool")},
        rewards=rewards,
    )
    assert advancement.to_json()["rewards"] == {
        "experience": 25,
        "loot": ["example:bonus"],
        "recipes": ["example:tool"],
        "function": "example:reward",
    }
    assert advancement.to_json()["criteria"]["crafted"]["trigger"] == "minecraft:recipe_crafted"


def test_advancement_components_remain_compatible_with_raw_json():
    advancement = Advancement(
        criteria={"legacy": {"trigger": "minecraft:tick"}},
        rewards={"experience": 3},
    )
    assert advancement.to_json()["criteria"]["legacy"] == {"trigger": "minecraft:tick"}
    assert advancement.to_json()["rewards"] == {"experience": 3}


def test_advancement_reward_validation():
    import pytest
    with pytest.raises(ValueError, match="cannot be negative"):
        AdvancementRewards(experience=-1)


def test_item_used_on_block_uses_correct_1_21_1_trigger_and_list_payload():
    trigger = AdvancementTrigger.item_used_on_block(
        {"condition": "minecraft:location_check", "predicate": {"block": {"blocks": "minecraft:oak_door"}}}
    ).to_json()
    assert trigger == {
        "trigger": "minecraft:item_used_on_block",
        "conditions": {
            "location": [
                {"condition": "minecraft:location_check", "predicate": {"block": {"blocks": "minecraft:oak_door"}}}
            ]
        },
    }


def test_advancement_allows_empty_requirement_group():
    advancement = Advancement(
        criteria={"never": AdvancementCriterion(AdvancementTrigger.impossible())},
        requirements=((),),
    )
    assert advancement.to_json()["requirements"] == [[]]


def test_location_trigger_uses_player_location_predicate():
    assert AdvancementTrigger.location(
        {"biomes": "minecraft:plains"}
    ).to_json() == {
        "trigger": "minecraft:location",
        "conditions": {"player": {"location": {"biomes": "minecraft:plains"}}},
    }
