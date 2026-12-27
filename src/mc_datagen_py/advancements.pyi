from typing import Any, Mapping
from .recipes import ItemStack
from .advancement_components import AdvancementCriterion, AdvancementRewards

class AdvancementDisplay:
    icon: ItemStack
    title: str | Mapping[str, Any]
    description: str | Mapping[str, Any]
    frame: str
    background: str | None
    show_toast: bool
    announce_to_chat: bool
    hidden: bool
    def __init__(self, icon: ItemStack, title: str | Mapping[str, Any], description: str | Mapping[str, Any], frame: str = ..., background: str | None = ..., show_toast: bool = ..., announce_to_chat: bool = ..., hidden: bool = ...) -> None: ...
    def __post_init__(self) -> None: ...
    def to_json(self) -> dict[str, Any]: ...

class Advancement:
    criteria: Mapping[str, AdvancementCriterion | Mapping[str, Any]]
    parent: str | None
    display: AdvancementDisplay | None
    requirements: tuple[tuple[str, ...], ...] | None
    rewards: AdvancementRewards | Mapping[str, Any] | None
    sends_telemetry_event: bool | None
    def __init__(self, criteria: Mapping[str, AdvancementCriterion | Mapping[str, Any]], parent: str | None = ..., display: AdvancementDisplay | None = ..., requirements: tuple[tuple[str, ...], ...] | None = ..., rewards: AdvancementRewards | Mapping[str, Any] | None = ..., sends_telemetry_event: bool | None = ...) -> None: ...
    def __post_init__(self) -> None: ...
    def to_json(self) -> dict[str, Any]: ...
