from typing import Any, Mapping, TypeAlias

IngredientInput: TypeAlias = "Ingredient | str | Mapping[str, Any]"

class Ingredient:
    item: str | None
    tag: str | None
    alternatives: tuple[Ingredient | str | Mapping[str, Any], ...]
    def __init__(self, item: str | None = ..., tag: str | None = ..., alternatives: tuple[Ingredient | str | Mapping[str, Any], ...] = ...) -> None: ...
    def __post_init__(self) -> None: ...
    @classmethod
    def of(cls, value: str | Ingredient | Mapping[str, Any]) -> Ingredient: ...
    def to_json(self) -> str | list[str]: ...

class ItemStack:
    item: str
    count: int
    components: Mapping[str, Any] | None
    def __init__(self, item: str, count: int = ..., components: Mapping[str, Any] | None = ...) -> None: ...
    def __post_init__(self) -> None: ...
    def to_json(self, *, include_count: bool = ...) -> dict[str, Any]: ...

class ShapedRecipe:
    pattern: tuple[str, ...]
    key: Mapping[str, Ingredient | str | Mapping[str, Any]]
    result: ItemStack
    category: str | None
    show_notification: bool | None
    group: str | None
    def __init__(self, pattern: tuple[str, ...], key: Mapping[str, Ingredient | str | Mapping[str, Any]], result: ItemStack, category: str | None = ..., show_notification: bool | None = ..., group: str | None = ...) -> None: ...
    def __post_init__(self) -> None: ...
    def to_json(self) -> dict[str, Any]: ...

class ShapelessRecipe:
    ingredients: tuple[Ingredient | str | Mapping[str, Any], ...]
    result: ItemStack
    category: str | None
    group: str | None
    show_notification: bool | None
    def __init__(self, ingredients: tuple[Ingredient | str | Mapping[str, Any], ...], result: ItemStack, category: str | None = ..., group: str | None = ..., show_notification: bool | None = ...) -> None: ...
    def __post_init__(self) -> None: ...
    def to_json(self) -> dict[str, Any]: ...

class CookingRecipe:
    ingredient: Ingredient | str | Mapping[str, Any]
    result: ItemStack
    experience: float
    cooking_time: int
    method: str
    category: str | None
    group: str | None
    show_notification: bool | None
    def __init__(self, ingredient: Ingredient | str | Mapping[str, Any], result: ItemStack, experience: float, cooking_time: int, method: str = ..., category: str | None = ..., group: str | None = ..., show_notification: bool | None = ...) -> None: ...
    def __post_init__(self) -> None: ...
    def to_json(self) -> dict[str, Any]: ...

class StonecuttingRecipe:
    ingredient: Ingredient | str | Mapping[str, Any]
    result: ItemStack
    group: str
    show_notification: bool | None
    def __init__(self, ingredient: Ingredient | str | Mapping[str, Any], result: ItemStack, group: str = ..., show_notification: bool | None = ...) -> None: ...
    def __post_init__(self) -> None: ...
    def to_json(self) -> dict[str, Any]: ...

class SmithingTransformRecipe:
    template: Ingredient | str | Mapping[str, Any]
    base: Ingredient | str | Mapping[str, Any]
    addition: Ingredient | str | Mapping[str, Any]
    result: ItemStack
    show_notification: bool | None
    def __init__(self, template: Ingredient | str | Mapping[str, Any], base: Ingredient | str | Mapping[str, Any], addition: Ingredient | str | Mapping[str, Any], result: ItemStack, show_notification: bool | None = ...) -> None: ...
    def __post_init__(self) -> None: ...
    def to_json(self) -> dict[str, Any]: ...
