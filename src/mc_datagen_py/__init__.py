"""Pythonic Minecraft data generation for Minecraft 1.21.1."""

from ._version import MINECRAFT_VERSION, PROJECT_VERSION, __version__
from .identifiers import Identifier
from .project import DatagenProject, WritableResource
from .providers import (
    ASSET_CATEGORIES,
    BinaryResource,
    DATA_REGISTRIES,
    TAG_REGISTRIES,
    ClientAssetProvider,
    DevelopmentProvider,
    ReportProvider,
    ServerDataProvider,
    TextResource,
    VanillaProvider,
    VanillaDatagen,
)
from .resources import Resource, asset_resource, data_resource
from .nbt import (parse_snbt, serialize_snbt, read_nbt, nbt_bytes, write_nbt, convert_nbt_to_snbt, convert_snbt_to_nbt)
from .neoforge import NeoForgeDataProvider, NeoForgeDatagen
from .packs import DataPack, ResourcePack
from .validation import PackType, ValidationIssue, ValidationResult, infer_pack_type, validate_pack
from .packaging import PackValidationError, package_pack
from .loot import CompositeLootEntry, LootEntry, LootPool, LootTable
from .loot_components import (BinomialNumber, ConstantNumber, EnchantmentLevelNumber, LootCondition, LootFunction, NumberProvider, ScoreNumber, StorageNumber, UniformNumber)
from .advancements import Advancement, AdvancementDisplay
from .advancement_components import AdvancementCriterion, AdvancementRewards, AdvancementTrigger
from .asset_components import BlockState, Model, ModelElement, ModelFace
from .sound_components import SoundDefinitions, SoundEntry, SoundEvent
from .worldgen import (Biome, ConfiguredCarver, ConfiguredFeature, NoiseSettings, PlacedFeature, Structure, StructureSet)
from .recipes import (
    CookingRecipe, Ingredient, ItemStack, ShapedRecipe, ShapelessRecipe,
    SmithingTransformRecipe, StonecuttingRecipe,
)

__all__ = [
    "MINECRAFT_VERSION",
    "PROJECT_VERSION",
    "__version__",
    "Identifier",
    "DatagenProject",
    "WritableResource",
    "DataPack",
    "ResourcePack",
    "PackType",
    "ValidationIssue",
    "ValidationResult",
    "infer_pack_type",
    "validate_pack",
    "PackValidationError",
    "package_pack",
    "Resource",
    "TextResource",
    "BinaryResource",
    "asset_resource",
    "data_resource",
    "parse_snbt",
    "serialize_snbt",
    "read_nbt",
    "nbt_bytes",
    "write_nbt",
    "convert_nbt_to_snbt",
    "convert_snbt_to_nbt",
    "VanillaDatagen",
    "VanillaProvider",
    "NeoForgeDatagen",
    "NeoForgeDataProvider",
    "ServerDataProvider",
    "ClientAssetProvider",
    "DevelopmentProvider",
    "ReportProvider",
    "DATA_REGISTRIES",
    "TAG_REGISTRIES",
    "ASSET_CATEGORIES",
    "Ingredient",
    "ItemStack",
    "ShapedRecipe",
    "ShapelessRecipe",
    "CookingRecipe",
    "StonecuttingRecipe",
    "SmithingTransformRecipe",
    "LootEntry",
    "CompositeLootEntry",
    "LootPool",
    "LootTable",
    "LootCondition",
    "LootFunction",
    "NumberProvider",
    "ConstantNumber",
    "UniformNumber",
    "BinomialNumber",
    "ScoreNumber",
    "StorageNumber",
    "EnchantmentLevelNumber",
    "Advancement",
    "AdvancementDisplay",
    "AdvancementTrigger",
    "AdvancementCriterion",
    "AdvancementRewards",
    "Biome",
    "ConfiguredFeature",
    "PlacedFeature",
    "ConfiguredCarver",
    "Structure",
    "StructureSet",
    "NoiseSettings",
    "Model",
    "ModelElement",
    "ModelFace",
    "BlockState",
    "SoundEntry",
    "SoundEvent",
    "SoundDefinitions",
]
