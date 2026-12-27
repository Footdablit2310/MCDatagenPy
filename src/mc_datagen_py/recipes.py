"""Typed builders for common vanilla Minecraft 1.21.1 recipes."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Sequence


def _identifier(value: str) -> str:
    if not isinstance(value, str) or not value or value.count(":") > 1:
        raise ValueError(f"Invalid item or tag identifier: {value!r}")
    namespace, sep, path = value.partition(":")
    if sep and (not namespace or not path):
        raise ValueError(f"Invalid item or tag identifier: {value!r}")
    return value if sep else f"minecraft:{value}"


@dataclass(frozen=True, slots=True)
class Ingredient:
    """One item, tag, or explicit list of ingredient alternatives."""

    item: str | None = None
    tag: str | None = None
    alternatives: tuple[Ingredient, ...] = ()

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
            return cls(item=value)
        if "item" in value:
            return cls(item=str(value["item"]))
        if "tag" in value:
            return cls(tag=str(value["tag"]))
        raise ValueError("Ingredient mappings must contain 'item' or 'tag'.")

    def to_json(self) -> dict[str, Any] | list[dict[str, Any]]:
        if self.item is not None:
            return {"item": self.item}
        if self.tag is not None:
            return {"tag": self.tag}
        return [entry.to_json() for entry in self.alternatives]  # type: ignore[misc]


@dataclass(frozen=True, slots=True)
class ItemStack:
    """A recipe output item stack."""

    item: str
    count: int = 1

    def __post_init__(self) -> None:
        object.__setattr__(self, "item", _identifier(self.item))
        if self.count < 1:
            raise ValueError("Item stack count must be at least one.")

    def to_json(self) -> dict[str, Any]:
        result: dict[str, Any] = {"id": self.item}
        if self.count != 1:
            result["count"] = self.count
        return result


@dataclass(frozen=True, slots=True)
class ShapedRecipe:
    pattern: tuple[str, ...]
    key: Mapping[str, Ingredient | str | Mapping[str, Any]]
    result: ItemStack
    category: str | None = None
    show_notification: bool | None = None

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

    def to_json(self) -> dict[str, Any]:
        data: dict[str, Any] = {
            "type": "minecraft:crafting_shaped",
            "pattern": list(self.pattern),
            "key": {symbol: Ingredient.of(value).to_json()
                    for symbol, value in self.key.items()},
            "result": self.result.to_json(),
        }
        if self.category is not None:
            data["category"] = self.category
        if self.show_notification is not None:
            data["show_notification"] = self.show_notification
        return data


@dataclass(frozen=True, slots=True)
class ShapelessRecipe:
    ingredients: tuple[Ingredient | str | Mapping[str, Any], ...]
    result: ItemStack
    category: str | None = None

    def __post_init__(self) -> None:
        if not 1 <= len(self.ingredients) <= 9:
            raise ValueError("A shapeless recipe needs between one and nine ingredients.")

    def to_json(self) -> dict[str, Any]:
        data: dict[str, Any] = {
            "type": "minecraft:crafting_shapeless",
            "ingredients": [Ingredient.of(value).to_json() for value in self.ingredients],
            "result": self.result.to_json(),
        }
        if self.category is not None:
            data["category"] = self.category
        return data


@dataclass(frozen=True, slots=True)
class CookingRecipe:
    ingredient: Ingredient | str | Mapping[str, Any]
    result: ItemStack
    experience: float
    cooking_time: int
    method: str = "smelting"
    category: str = "misc"

    def __post_init__(self) -> None:
        if self.method not in {"smelting", "blasting", "smoking", "campfire_cooking"}:
            raise ValueError(f"Unsupported cooking recipe method: {self.method!r}")
        if self.experience < 0 or self.cooking_time < 1:
            raise ValueError("Experience must be non-negative and cooking time positive.")
        if self.category not in {"food", "blocks", "misc"}:
            raise ValueError(f"Invalid cooking recipe category: {self.category!r}")

    def to_json(self) -> dict[str, Any]:
        return {
            "type": f"minecraft:{self.method}",
            "ingredient": Ingredient.of(self.ingredient).to_json(),
            "result": self.result.item,
            "experience": self.experience,
            "cookingtime": self.cooking_time,
            "category": self.category,
        }


@dataclass(frozen=True, slots=True)
class StonecuttingRecipe:
    ingredient: Ingredient | str | Mapping[str, Any]
    result: ItemStack
    group: str = ""

    def to_json(self) -> dict[str, Any]:
        data: dict[str, Any] = {
            "type": "minecraft:stonecutting",
            "ingredient": Ingredient.of(self.ingredient).to_json(),
            "result": self.result.item,
        }
        if self.result.count != 1:
            data["count"] = self.result.count
        if self.group:
            data["group"] = self.group
        return data


@dataclass(frozen=True, slots=True)
class SmithingTransformRecipe:
    template: Ingredient | str | Mapping[str, Any]
    base: Ingredient | str | Mapping[str, Any]
    addition: Ingredient | str | Mapping[str, Any]
    result: ItemStack

    def to_json(self) -> dict[str, Any]:
        return {
            "type": "minecraft:smithing_transform",
            "template": Ingredient.of(self.template).to_json(),
            "base": Ingredient.of(self.base).to_json(),
            "addition": Ingredient.of(self.addition).to_json(),
            "result": self.result.to_json(),
        }
