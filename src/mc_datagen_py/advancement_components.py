"""Typed advancement triggers, criteria, and rewards for Minecraft 1.21.1."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Sequence


JsonObject = Mapping[str, Any]


@dataclass(frozen=True, slots=True)
class AdvancementTrigger:
    """A vanilla advancement trigger and its codec-specific condition payload.

    Use :meth:`of` for any vanilla trigger. Convenience constructors cover
    common triggers while leaving their condition payloads extensible.
    """
    trigger: str
    conditions: JsonObject | None = None

    def __post_init__(self) -> None:
        if not self.trigger or self.trigger.count(":") > 1:
            raise ValueError(f"Invalid advancement trigger identifier: {self.trigger!r}")

    def to_json(self) -> dict[str, Any]:
        result: dict[str, Any] = {"trigger": self.trigger}
        if self.conditions is not None:
            result["conditions"] = dict(self.conditions)
        return result

    @classmethod
    def of(cls, trigger: str, **conditions: Any) -> AdvancementTrigger:
        return cls(trigger, conditions or None)

    @classmethod
    def tick(cls) -> AdvancementTrigger:
        return cls("minecraft:tick")

    @classmethod
    def impossible(cls) -> AdvancementTrigger:
        return cls("minecraft:impossible")

    @classmethod
    def inventory_changed(cls, *, items: tuple[JsonObject, ...] = (),
                          slots: JsonObject | None = None) -> AdvancementTrigger:
        conditions: dict[str, Any] = {}
        if items:
            conditions["items"] = [dict(item) for item in items]
        if slots is not None:
            conditions["slots"] = dict(slots)
        return cls("minecraft:inventory_changed", conditions or None)

    @classmethod
    def consume_item(cls, item: JsonObject | str) -> AdvancementTrigger:
        payload = {"items": [item]} if isinstance(item, str) else dict(item)
        return cls("minecraft:consume_item", {"item": payload})

    @classmethod
    def player_killed_entity(cls, *, entity: JsonObject | None = None,
                             killing_blow: JsonObject | None = None) -> AdvancementTrigger:
        conditions: dict[str, Any] = {}
        if entity is not None:
            conditions["entity"] = dict(entity)
        if killing_blow is not None:
            conditions["killing_blow"] = dict(killing_blow)
        return cls("minecraft:player_killed_entity", conditions or None)

    @classmethod
    def entity_killed_player(cls, *, entity: JsonObject | None = None,
                             killing_blow: JsonObject | None = None) -> AdvancementTrigger:
        conditions: dict[str, Any] = {}
        if entity is not None:
            conditions["entity"] = dict(entity)
        if killing_blow is not None:
            conditions["killing_blow"] = dict(killing_blow)
        return cls("minecraft:entity_killed_player", conditions or None)

    @classmethod
    def recipe_crafted(cls, recipe_id: str, *, ingredients: tuple[JsonObject, ...] = ()) -> AdvancementTrigger:
        return cls("minecraft:recipe_crafted", {
            "recipe_id": recipe_id,
            "ingredients": [dict(item) for item in ingredients],
        })

    @classmethod
    def effects_changed(cls, *, effects: JsonObject | None = None,
                        source: JsonObject | None = None) -> AdvancementTrigger:
        conditions: dict[str, Any] = {}
        if effects is not None:
            conditions["effects"] = dict(effects)
        if source is not None:
            conditions["source"] = dict(source)
        return cls("minecraft:effects_changed", conditions or None)

    @classmethod
    def changed_dimension(cls, *, from_dimension: str | None = None,
                          to: str | None = None) -> AdvancementTrigger:
        conditions: dict[str, Any] = {}
        if from_dimension is not None:
            conditions["from"] = from_dimension
        if to is not None:
            conditions["to"] = to
        return cls("minecraft:changed_dimension", conditions or None)

    @classmethod
    def location(cls, predicate: JsonObject) -> AdvancementTrigger:
        return cls("minecraft:location", {"player": {"location": dict(predicate)}})

    @classmethod
    def enter_block(cls, *, block: str | None = None,
                    state: JsonObject | None = None) -> AdvancementTrigger:
        conditions: dict[str, Any] = {}
        if block is not None:
            conditions["block"] = block
        if state is not None:
            conditions["state"] = dict(state)
        return cls("minecraft:enter_block", conditions or None)

    @classmethod
    def item_used_on_block(cls, location: JsonObject | Sequence[JsonObject]) -> AdvancementTrigger:
        predicates = [dict(location)] if isinstance(location, Mapping) else [dict(item) for item in location]
        if not predicates:
            raise ValueError("item_used_on_block requires at least one location predicate.")
        return cls("minecraft:item_used_on_block", {"location": predicates})


@dataclass(frozen=True, slots=True)
class AdvancementCriterion:
    """One named advancement criterion backed by a trigger."""
    trigger: AdvancementTrigger | str
    conditions: JsonObject | None = None

    def to_json(self) -> dict[str, Any]:
        if isinstance(self.trigger, AdvancementTrigger):
            data = self.trigger.to_json()
            if self.conditions is not None:
                if "conditions" in data:
                    raise ValueError("Specify conditions on either the trigger or criterion, not both.")
                data["conditions"] = dict(self.conditions)
            return data
        result: dict[str, Any] = {"trigger": self.trigger}
        if self.conditions is not None:
            result["conditions"] = dict(self.conditions)
        return result

    @classmethod
    def of(cls, trigger: str, **conditions: Any) -> AdvancementCriterion:
        return cls(AdvancementTrigger.of(trigger, **conditions))

    @classmethod
    def recipe_crafted(cls, recipe_id: str, *, ingredients: tuple[JsonObject, ...] = ()) -> AdvancementCriterion:
        return cls(AdvancementTrigger.recipe_crafted(recipe_id, ingredients=ingredients))


@dataclass(frozen=True, slots=True)
class AdvancementRewards:
    """Typed reward payload attached to an advancement."""
    experience: int = 0
    loot: tuple[str, ...] = ()
    recipes: tuple[str, ...] = ()
    function: str | None = None

    def __post_init__(self) -> None:
        if self.experience < 0:
            raise ValueError("Advancement reward experience cannot be negative.")
        if self.function is not None and not self.function:
            raise ValueError("Advancement reward function cannot be empty.")

    def to_json(self) -> dict[str, Any]:
        result: dict[str, Any] = {}
        if self.experience:
            result["experience"] = self.experience
        if self.loot:
            result["loot"] = list(self.loot)
        if self.recipes:
            result["recipes"] = list(self.recipes)
        if self.function is not None:
            result["function"] = self.function
        return result
