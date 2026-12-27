"""Typed loot table builders for vanilla Minecraft 1.21.1."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, TypeAlias

JsonObject: TypeAlias = Mapping[str, Any]
from .loot_components import (\n    BinomialNumber, ConstantNumber, EnchantmentLevelNumber, LootCondition, LootFunction,\n    NumberProvider, ScoreNumber, StorageNumber, UniformNumber,\n)\n\n\ndef _encode(value: Any) -> Any:\n    if hasattr(value, "to_json"):\n        return value.to_json()\n    if isinstance(value, Mapping):\n        return {key: _encode(item) for key, item in value.items()}\n    if isinstance(value, (tuple, list)):\n        return [_encode(item) for item in value]\n    return value


def _resource_id(value: str) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError("A loot resource identifier cannot be empty.")
    if value.count(":") > 1 or value.startswith(":") or value.endswith(":"):
        raise ValueError(f"Invalid resource identifier: {value!r}")
    return value if ":" in value else f"minecraft:{value}"


@dataclass(frozen=True, slots=True)
class LootEntry:
    """A loot entry, including basic and named entry variants."""

    entry_type: str
    name: str | None = None
    weight: int = 1
    quality: int = 0
    expand: bool | None = None
    conditions: tuple[LootCondition | JsonObject, ...] = ()
    functions: tuple[LootFunction | JsonObject, ...] = ()

    def __post_init__(self) -> None:
        if self.entry_type not in {"item", "tag", "empty", "loot_table", "dynamic"}:
            raise ValueError("Supported entry types are item, tag, empty, loot_table, and dynamic.")
        if self.entry_type == "empty" and self.name is not None:
            raise ValueError("An empty loot entry cannot have a name.")
        if self.entry_type != "empty" and self.name is None:
            raise ValueError("Item and tag loot entries require a name.")
        if self.name is not None:
            object.__setattr__(self, "name", _resource_id(self.name))
        if self.weight < 1:
            raise ValueError("Loot entry weight must be positive.")

    @classmethod
    def item(cls, item: str, **kwargs: Any) -> LootEntry:
        return cls("item", item, **kwargs)

    @classmethod
    def tag(cls, tag: str, *, expand: bool = True, **kwargs: Any) -> LootEntry:
        return cls("tag", tag, expand=expand, **kwargs)

    @classmethod
    def empty(cls, **kwargs: Any) -> LootEntry:
        return cls("empty", **kwargs)

    @classmethod
    def table(cls, table: str, **kwargs: Any) -> LootEntry:
        return cls("loot_table", table, **kwargs)

    @classmethod
    def dynamic(cls, name: str, **kwargs: Any) -> LootEntry:
        return cls("dynamic", name, **kwargs)

    def to_json(self) -> dict[str, Any]:
        data: dict[str, Any] = {"type": f"minecraft:{self.entry_type}"}
        if self.name is not None:
            data["name"] = self.name
        if self.weight != 1:
            data["weight"] = self.weight
        if self.quality:
            data["quality"] = self.quality
        if self.expand is not None:
            data["expand"] = self.expand
        if self.conditions:
            data["conditions"] = [_encode(value) for value in self.conditions]
        if self.functions:
            data["functions"] = [_encode(value) for value in self.functions]
        return data


@dataclass(frozen=True, slots=True)
class CompositeLootEntry:
    """A group, alternatives, or sequence entry containing child entries."""

    entry_type: str
    children: tuple[LootEntry | CompositeLootEntry | JsonObject, ...]
    conditions: tuple[JsonObject, ...] = ()
    functions: tuple[LootFunction | JsonObject, ...] = ()

    def __post_init__(self) -> None:
        if self.entry_type not in {"alternatives", "group", "sequence"}:
            raise ValueError("Composite loot entry must be alternatives, group, or sequence.")
        if not self.children:
            raise ValueError("A composite loot entry must contain child entries.")

    def to_json(self) -> dict[str, Any]:
        data: dict[str, Any] = {
            "type": f"minecraft:{self.entry_type}",
            "children": [child.to_json() if isinstance(child, (LootEntry, CompositeLootEntry)) else dict(child)
                         for child in self.children],
        }
        if self.conditions:
            data["conditions"] = [dict(value) for value in self.conditions]
        if self.functions:
            data["functions"] = [dict(value) for value in self.functions]
        return data


@dataclass(frozen=True, slots=True)
class LootPool:
    """One independently rolled pool in a loot table."""

    entries: tuple[LootEntry | CompositeLootEntry | JsonObject, ...]
    rolls: NumberProvider = 1
    bonus_rolls: NumberProvider = 0
    conditions: tuple[JsonObject, ...] = ()
    functions: tuple[JsonObject, ...] = ()

    def __post_init__(self) -> None:
        if not self.entries:
            raise ValueError("A loot pool must contain at least one entry.")
        if isinstance(self.rolls, (int, float)) and self.rolls < 0:
            raise ValueError("Loot pool rolls cannot be negative.")
        if isinstance(self.bonus_rolls, (int, float)) and self.bonus_rolls < 0:
            raise ValueError("Loot pool bonus rolls cannot be negative.")

    def to_json(self) -> dict[str, Any]:
        data: dict[str, Any] = {
            "rolls": _encode(self.rolls),
            "entries": [entry.to_json() if isinstance(entry, (LootEntry, CompositeLootEntry)) else dict(entry)
                        for entry in self.entries],
        }
        if self.bonus_rolls != 0:
            data["bonus_rolls"] = self.bonus_rolls
        if self.conditions:
            data["conditions"] = [dict(value) for value in self.conditions]
        if self.functions:
            data["functions"] = [dict(value) for value in self.functions]
        return data


@dataclass(frozen=True, slots=True)
class LootTable:
    """A complete loot table with typed pools and raw codec extensions."""

    table_type: str
    pools: tuple[LootPool | JsonObject, ...]
    random_sequence: str | None = None
    functions: tuple[JsonObject, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "table_type", _resource_id(self.table_type))
        if not self.pools:
            raise ValueError("A loot table must contain at least one pool.")
        if self.random_sequence is not None:
            object.__setattr__(self, "random_sequence", _resource_id(self.random_sequence))

    def to_json(self) -> dict[str, Any]:
        data: dict[str, Any] = {
            "type": self.table_type,
            "pools": [pool.to_json() if isinstance(pool, LootPool) else dict(pool)
                      for pool in self.pools],
        }
        if self.random_sequence is not None:
            data["random_sequence"] = self.random_sequence
        if self.functions:
            data["functions"] = [dict(value) for value in self.functions]
        return data
