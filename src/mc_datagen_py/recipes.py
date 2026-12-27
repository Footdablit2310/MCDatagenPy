"""Typed builders for common vanilla Minecraft 1.21.1 recipes."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, TypeAlias


IngredientInput: TypeAlias = "Ingredient | str | Mapping[str, Any]"


def _identifier(value: str) -> str:
    if not isinstance(value, str) or not value or value.count(":") > 1:
        raise ValueError(f"Invalid item or tag identifier: {value!r}")
    namespace, sep, path = value.partition(":")
    if sep and (not namespace or not path):
        raise ValueError(f"Invalid item or tag identifier: {value!r}")
    return value if sep else f"minecraft:{value}"


@dataclass(frozen=True, slots=True)
class Ingredient:
    """A recipe ingredient encoded as an ID, #tag, or list of alternatives."""

    item: str | None = None
    tag: str | None = None
    alternatives: tuple[Ingredient | str | Mapping[str, Any], ...] = ()

    def __post_init__(self) -> None:
        selected = sum((self.item is not None, self.tag is not None, bool(self.alternatives)))
        if selected != 1:
            raise ValueError("An ingredient needs exactly one of item, tag, or alternatives.")
        if self.item is not None:
            object.__setattr__(self, "item", _identifier(self.item))
        if self.tag is not None:
            object.__setattr__(self, "tag", _identifier(self.tag))
        if self.alternatives and len(self.alternatives) < 2:
            raise ValueError("Ingredient alternatives must contain at least two entries.")

    @classmethod
    def of(cls, value: str | Ingredient | Mapping[str, Any]) -> Ingredient:
        if isinstance(value, cls):
            return value
        if isinstance(value, str):
            return cls(tag=value[1:]) if value.startswith("#") else cls(item=value)
        if not isinstance(value, Mapping):
            raise TypeError("Ingredient must be a string, Ingredient, or item/tag mapping.")
        if "item" in value:
            return cls(item=str(value["item"]))
        if "tag" in value:
            return cls(tag=str(value["tag"]))
        raise ValueError("Ingredient mappings must contain 'item' or 'tag'.")

    def to_json(self) -> str | list[str]:
        if self.item is not None:
            return self.item
        if self.tag is not None:
            return f"#{self.tag}"
        encoded: list[str] = []
        for entry in self.alternatives:
            value = Ingredient.of(entry).to_json()
            if isinstance(value, list):
                encoded.extend(value)
            else:
                encoded.append(value)
        return encoded


@dataclass(frozen=True, slots=True)
class ItemStack:
    """An item-stack result using the 1.21.1 ID/count/components format."""

    item: str
    count: int = 1
    components: Mapping[str, Any] | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "item", _identifier(self.item))
        if not isinstance(self.count, int) or isinstance(self.count, bool) or self.count < 1:
            raise ValueError("Item stack count must be a positive integer.")

    def to_json(self, *, include_count: bool = True) -> dict[str, Any]:
        result: dict[str, Any] = {"id": self.item}
        if include_count and self.count != 1:
            result["count"] = self.count
        if self.components is not None:
            result["components"] = dict(self.components)
        return result


@dataclass(frozen=True, slots=True)
class ShapedRecipe:
    pattern: tuple[str, ...]
    key: Mapping[str, Ingredient | str | Mapping[str, Any]]
    result: ItemStack
    category: str | None = None
    show_notification: bool | None = None
    group: str | None = None

    def __post_init__(self) -> None:
        if not 1 <= len(self.pattern) <= 3:
            raise ValueError("A crafting pattern must have between one and three rows.")
        width = len(self.pattern[0])
        if not 1 <= width <= 3 or any(len(row) != width for row in self.pattern):
            raise ValueError("Crafting pattern rows must have equal width from one to three.")
        used = {char for row in self.pattern for char in row if char != " "}
        if not used or used != set(self.key):
            raise ValueError("Recipe key must define every used symbol and no unused symbols.")
        if any(len(symbol) != 1 or symbol == " " for symbol in self.key):
            raise ValueError("Recipe key symbols must be one non-space character.")
        if self.category is not None and self.category not in {"equipment", "building", "misc", "redstone"}:
            raise ValueError("Invalid crafting recipe category.")
        if self.show_notification is not None and not isinstance(self.show_notification, bool):
            raise TypeError("show_notification must be a boolean.")

    def to_json(self) -> dict[str, Any]:
        data: dict[str, Any] = {
            "type": "minecraft:crafting_shaped",
            "pattern": list(self.pattern),
            "key": {symbol: Ingredient.of(value).to_json() for symbol, value in self.key.items()},
            "result": self.result.to_json(),
        }
        if self.category is not None:
            data["category"] = self.category
        if self.show_notification is not None:
            data["show_notification"] = self.show_notification
        if self.group is not None:
            data["group"] = self.group
        return data


@dataclass(frozen=True, slots=True)
class ShapelessRecipe:
    ingredients: tuple[Ingredient | str | Mapping[str, Any], ...]
    result: ItemStack
    category: str | None = None
    group: str | None = None
    show_notification: bool | None = None

    def __post_init__(self) -> None:
        if not 1 <= len(self.ingredients) <= 9:
            raise ValueError("A shapeless recipe needs between one and nine ingredients.")
        if self.category is not None and self.category not in {"equipment", "building", "misc", "redstone"}:
            raise ValueError("Invalid crafting recipe category.")
        if self.show_notification is not None and not isinstance(self.show_notification, bool):
            raise TypeError("show_notification must be a boolean.")

    def to_json(self) -> dict[str, Any]:
        data: dict[str, Any] = {
            "type": "minecraft:crafting_shapeless",
            "ingredients": [Ingredient.of(value).to_json() for value in self.ingredients],
            "result": self.result.to_json(),
        }
        if self.category is not None:
            data["category"] = self.category
        if self.group is not None:
            data["group"] = self.group
        if self.show_notification is not None:
            data["show_notification"] = self.show_notification
        return data


@dataclass(frozen=True, slots=True)
class CookingRecipe:
    ingredient: Ingredient | str | Mapping[str, Any]
    result: ItemStack
    experience: float
    cooking_time: int
    method: str = "smelting"
    category: str | None = None
    group: str | None = None
    show_notification: bool | None = None

    def __post_init__(self) -> None:
        if self.method not in {"smelting", "blasting", "smoking", "campfire_cooking"}:
            raise ValueError(f"Unsupported cooking recipe method: {self.method!r}")
        if not isinstance(self.experience, (int, float)) or isinstance(self.experience, bool) or self.experience < 0:
            raise ValueError("Experience must be a non-negative number.")
        if not isinstance(self.cooking_time, int) or isinstance(self.cooking_time, bool) or self.cooking_time < 1:
            raise ValueError("Cooking time must be a positive integer.")
        if self.result.count != 1:
            raise ValueError("Cooking recipe results do not support a count field.")
        allowed = {
            "smelting": {"food", "blocks", "misc"},
            "blasting": {"blocks", "misc"},
            "smoking": {"food"},
            "campfire_cooking": {"food"},
        }[self.method]
        if self.category is not None and self.category not in allowed:
            raise ValueError(f"Invalid category for {self.method}: {self.category!r}")
        if self.show_notification is not None and not isinstance(self.show_notification, bool):
            raise TypeError("show_notification must be a boolean.")

    def to_json(self) -> dict[str, Any]:
        data: dict[str, Any] = {
            "type": f"minecraft:{self.method}",
            "ingredient": Ingredient.of(self.ingredient).to_json(),
            "result": self.result.to_json(include_count=False),
            "experience": self.experience,
            "cookingtime": self.cooking_time,
        }
        if self.category is not None:
            data["category"] = self.category
        if self.group is not None:
            data["group"] = self.group
        if self.show_notification is not None:
            data["show_notification"] = self.show_notification
        return data


@dataclass(frozen=True, slots=True)
class StonecuttingRecipe:
    ingredient: Ingredient | str | Mapping[str, Any]
    result: ItemStack
    group: str = ""
    show_notification: bool | None = None

    def __post_init__(self) -> None:
        if self.show_notification is not None and not isinstance(self.show_notification, bool):
            raise TypeError("show_notification must be a boolean.")

    def to_json(self) -> dict[str, Any]:
        data: dict[str, Any] = {
            "type": "minecraft:stonecutting",
            "ingredient": Ingredient.of(self.ingredient).to_json(),
            "result": self.result.to_json(),
        }
        if self.group:
            data["group"] = self.group
        if self.show_notification is not None:
            data["show_notification"] = self.show_notification
        return data


@dataclass(frozen=True, slots=True)
class SmithingTransformRecipe:
    template: Ingredient | str | Mapping[str, Any]
    base: Ingredient | str | Mapping[str, Any]
    addition: Ingredient | str | Mapping[str, Any]
    result: ItemStack
    show_notification: bool | None = None

    def __post_init__(self) -> None:
        if self.show_notification is not None and not isinstance(self.show_notification, bool):
            raise TypeError("show_notification must be a boolean.")

    def to_json(self) -> dict[str, Any]:
        data: dict[str, Any] = {
            "type": "minecraft:smithing_transform",
            "template": Ingredient.of(self.template).to_json(),
            "base": Ingredient.of(self.base).to_json(),
            "addition": Ingredient.of(self.addition).to_json(),
            "result": self.result.to_json(),
        }
        if self.show_notification is not None:
            data["show_notification"] = self.show_notification
        return data
