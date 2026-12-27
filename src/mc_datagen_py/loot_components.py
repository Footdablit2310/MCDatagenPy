"""Typed vanilla loot conditions, functions, and number providers."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, TypeAlias

JsonObject: TypeAlias = Mapping[str, Any]


def _encode(value: Any) -> Any:
    if hasattr(value, "to_json"):
        return value.to_json()
    if isinstance(value, Mapping):
        return {key: _encode(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [_encode(item) for item in value]
    return value


@dataclass(frozen=True, slots=True)
class ConstantNumber:
    value: int | float
    def to_json(self) -> dict[str, Any]:
        return {"type": "minecraft:constant", "value": self.value}


@dataclass(frozen=True, slots=True)
class UniformNumber:
    minimum: int | float
    maximum: int | float
    def __post_init__(self) -> None:
        if self.minimum > self.maximum:
            raise ValueError("Uniform number provider minimum cannot exceed maximum.")
    def to_json(self) -> dict[str, Any]:
        return {"type": "minecraft:uniform", "min": self.minimum, "max": self.maximum}


@dataclass(frozen=True, slots=True)
class BinomialNumber:
    n: int
    p: float
    def __post_init__(self) -> None:
        if self.n < 0 or not 0 <= self.p <= 1:
            raise ValueError("Binomial number provider requires n >= 0 and p between 0 and 1.")
    def to_json(self) -> dict[str, Any]:
        return {"type": "minecraft:binomial", "n": self.n, "p": self.p}


@dataclass(frozen=True, slots=True)
class ScoreNumber:
    target: str | JsonObject
    score: str
    scale: float = 1.0
    def to_json(self) -> dict[str, Any]:
        target = (
            {"type": "context", "target": self.target}
            if isinstance(self.target, str) else dict(self.target)
        )
        return {"type": "minecraft:score", "target": target, "score": self.score, "scale": self.scale}


@dataclass(frozen=True, slots=True)
class StorageNumber:
    storage: str
    path: str
    scale: float = 1.0
    def to_json(self) -> dict[str, Any]:
        return {"type": "minecraft:storage", "storage": self.storage, "path": self.path, "scale": self.scale}


@dataclass(frozen=True, slots=True)
class EnchantmentLevelNumber:
    amount: float = 1.0
    limit: float = 0.0
    def to_json(self) -> dict[str, Any]:
        return {"type": "minecraft:enchantment_level", "amount": self.amount, "limit": self.limit}


NumberProvider: TypeAlias = int | float | JsonObject | ConstantNumber | UniformNumber | BinomialNumber | ScoreNumber | StorageNumber | EnchantmentLevelNumber


@dataclass(frozen=True, slots=True)
class LootCondition:
    """A condition object using a vanilla loot-condition codec identifier."""
    condition_type: str
    fields: JsonObject
    def __post_init__(self) -> None:
        if not self.condition_type:
            raise ValueError("Loot condition type cannot be empty.")
    def to_json(self) -> dict[str, Any]:
        return {"condition": self.condition_type, **_encode(self.fields)}
    @classmethod
    def of(cls, condition_type: str, **fields: Any) -> LootCondition:
        return cls(condition_type, fields)
    @classmethod
    def random_chance(cls, chance: float) -> LootCondition:
        if not 0 <= chance <= 1:
            raise ValueError("Random chance must be between 0 and 1.")
        return cls.of("minecraft:random_chance", chance=chance)
    @classmethod
    def killed_by_player(cls) -> LootCondition:
        return cls.of("minecraft:killed_by_player")
    @classmethod
    def survives_explosion(cls) -> LootCondition:
        return cls.of("minecraft:survives_explosion")
    @classmethod
    def weather_check(cls, *, raining: bool | None = None, thundering: bool | None = None) -> LootCondition:
        fields = {}
        if raining is not None: fields["raining"] = raining
        if thundering is not None: fields["thundering"] = thundering
        if not fields: raise ValueError("Weather check needs raining and/or thundering.")
        return cls.of("minecraft:weather_check", **fields)
    @classmethod
    def time_check(cls, value: int, period: int | None = None) -> LootCondition:
        fields = {"value": {"min": value, "max": value}}
        if period is not None: fields["period"] = period
        return cls.of("minecraft:time_check", **fields)
    @classmethod
    def location_check(cls, predicate: JsonObject, *, offset: tuple[int, int, int] | None = None) -> LootCondition:
        return cls.of("minecraft:location_check", predicate=predicate,
                      **({"offset": list(offset)} if offset is not None else {}))
    @classmethod
    def match_tool(cls, predicate: JsonObject) -> LootCondition:
        return cls.of("minecraft:match_tool", predicate=predicate)
    @classmethod
    def entity_properties(cls, entity: str, predicate: JsonObject) -> LootCondition:
        return cls.of("minecraft:entity_properties", entity=entity, predicate=predicate)
    @classmethod
    def value_check(cls, value: NumberProvider, range: Any) -> LootCondition:
        return cls.of("minecraft:value_check", value=_encode(value), range=range)
    @classmethod
    def table_bonus(cls, enchantment: str, chances: tuple[float, ...]) -> LootCondition:
        if not chances or any(not 0 <= chance <= 1 for chance in chances):
            raise ValueError("Table bonus needs chances between 0 and 1.")
        return cls.of("minecraft:table_bonus", enchantment=enchantment, chances=list(chances))
    @classmethod
    def all_of(cls, *terms: LootCondition | JsonObject) -> LootCondition:
        if not terms: raise ValueError("all_of requires at least one condition.")
        return cls.of("minecraft:all_of", terms=[_encode(term) for term in terms])
    @classmethod
    def any_of(cls, *terms: LootCondition | JsonObject) -> LootCondition:
        if not terms: raise ValueError("any_of requires at least one condition.")
        return cls.of("minecraft:any_of", terms=[_encode(term) for term in terms])
    @classmethod
    def inverted(cls, term: LootCondition | JsonObject) -> LootCondition:
        return cls.of("minecraft:inverted", term=_encode(term))


@dataclass(frozen=True, slots=True)
class LootFunction:
    """A function object using a vanilla loot-function codec identifier."""
    function_type: str
    fields: JsonObject
    conditions: tuple[LootCondition | JsonObject, ...] = ()
    def to_json(self) -> dict[str, Any]:
        data = {"function": self.function_type, **_encode(self.fields)}
        if self.conditions: data["conditions"] = [_encode(item) for item in self.conditions]
        return data
    @classmethod
    def of(cls, function_type: str, **fields: Any) -> LootFunction:
        return cls(function_type, fields)
    @classmethod
    def set_count(cls, count: NumberProvider, *, add: bool = False, conditions: tuple = ()) -> LootFunction:
        return cls("minecraft:set_count", {"count": _encode(count), "add": add}, conditions)
    @classmethod
    def set_damage(cls, damage: NumberProvider, *, conditions: tuple = ()) -> LootFunction:
        return cls("minecraft:set_damage", {"damage": _encode(damage)}, conditions)
    @classmethod
    def enchant_with_levels(cls, levels: NumberProvider, *, treasure: bool = False, conditions: tuple = ()) -> LootFunction:
        return cls("minecraft:enchant_with_levels", {"levels": _encode(levels), "treasure": treasure}, conditions)
    @classmethod
    def enchant_randomly(cls, *, enchantments: tuple[str, ...] | None = None, conditions: tuple = ()) -> LootFunction:
        fields = {} if enchantments is None else {"enchantments": list(enchantments)}
        return cls("minecraft:enchant_randomly", fields, conditions)
    @classmethod
    def set_components(cls, components: JsonObject, *, conditions: tuple = ()) -> LootFunction:
        return cls("minecraft:set_components", {"components": components}, conditions)
    @classmethod
    def copy_components(cls, source: str, *, include: tuple[str, ...] = (), exclude: tuple[str, ...] = (), conditions: tuple = ()) -> LootFunction:
        if bool(include) == bool(exclude):
            raise ValueError("copy_components requires exactly one of include or exclude.")
        key, values = ("include", include) if include else ("exclude", exclude)
        return cls("minecraft:copy_components", {"source": source, key: list(values)}, conditions)
    @classmethod
    def looting_enchant(cls, count: NumberProvider, *, conditions: tuple = ()) -> LootFunction:
        return cls("minecraft:looting_enchant", {"count": _encode(count)}, conditions)
    @classmethod
    def limit_count(cls, limit: JsonObject, *, conditions: tuple = ()) -> LootFunction:
        return cls("minecraft:limit_count", {"limit": limit}, conditions)
    @classmethod
    def explosion_decay(cls, *, conditions: tuple = ()) -> LootFunction:
        return cls("minecraft:explosion_decay", {}, conditions)
    @classmethod
    def furnace_smelt(cls, *, conditions: tuple = ()) -> LootFunction:
        return cls("minecraft:furnace_smelt", {}, conditions)
