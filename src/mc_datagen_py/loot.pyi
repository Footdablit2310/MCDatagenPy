from typing import Any, Mapping, TypeAlias
from .loot_components import (
    BinomialNumber, ConstantNumber, EnchantmentLevelNumber, LootCondition,
    LootFunction, NumberProvider, ScoreNumber, StorageNumber, UniformNumber,
)

JsonObject: TypeAlias = Mapping[str, Any]

class LootEntry:
    entry_type: str
    name: str | None
    weight: int
    quality: int
    expand: bool | None
    conditions: tuple[LootCondition | JsonObject, ...]
    functions: tuple[LootFunction | JsonObject, ...]
    def __init__(self, entry_type: str, name: str | None = ..., weight: int = ..., quality: int = ..., expand: bool | None = ..., conditions: tuple[LootCondition | JsonObject, ...] = ..., functions: tuple[LootFunction | JsonObject, ...] = ...) -> None: ...
    @classmethod
    def item(cls, item: str, **kwargs: Any) -> LootEntry: ...
    @classmethod
    def tag(cls, tag: str, *, expand: bool = ..., **kwargs: Any) -> LootEntry: ...
    @classmethod
    def empty(cls, **kwargs: Any) -> LootEntry: ...
    @classmethod
    def table(cls, table: str, **kwargs: Any) -> LootEntry: ...
    @classmethod
    def dynamic(cls, name: str, **kwargs: Any) -> LootEntry: ...
    def __post_init__(self) -> None: ...
    def to_json(self) -> dict[str, Any]: ...

class CompositeLootEntry:
    entry_type: str
    children: tuple[LootEntry | CompositeLootEntry | JsonObject, ...]
    conditions: tuple[LootCondition | JsonObject, ...]
    functions: tuple[LootFunction | JsonObject, ...]
    def __init__(self, entry_type: str, children: tuple[LootEntry | CompositeLootEntry | JsonObject, ...], conditions: tuple[LootCondition | JsonObject, ...] = ..., functions: tuple[LootFunction | JsonObject, ...] = ...) -> None: ...
    def __post_init__(self) -> None: ...
    def to_json(self) -> dict[str, Any]: ...

class LootPool:
    entries: tuple[LootEntry | CompositeLootEntry | JsonObject, ...]
    rolls: NumberProvider
    bonus_rolls: NumberProvider
    conditions: tuple[LootCondition | JsonObject, ...]
    functions: tuple[LootFunction | JsonObject, ...]
    def __init__(self, entries: tuple[LootEntry | CompositeLootEntry | JsonObject, ...], rolls: NumberProvider = ..., bonus_rolls: NumberProvider = ..., conditions: tuple[LootCondition | JsonObject, ...] = ..., functions: tuple[LootFunction | JsonObject, ...] = ...) -> None: ...
    def __post_init__(self) -> None: ...
    def to_json(self) -> dict[str, Any]: ...

class LootTable:
    table_type: str
    pools: tuple[LootPool | JsonObject, ...]
    random_sequence: str | None
    functions: tuple[LootFunction | JsonObject, ...]
    def __init__(self, table_type: str, pools: tuple[LootPool | JsonObject, ...], random_sequence: str | None = ..., functions: tuple[LootFunction | JsonObject, ...] = ...) -> None: ...
    def __post_init__(self) -> None: ...
    def to_json(self) -> dict[str, Any]: ...
