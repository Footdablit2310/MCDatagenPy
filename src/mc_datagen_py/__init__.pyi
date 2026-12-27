"""Pythonic Minecraft data generation for Minecraft 1.21.1."""
from ._version import MINECRAFT_VERSION as MINECRAFT_VERSION, PROJECT_VERSION as PROJECT_VERSION, __version__ as __version__
from .identifiers import Identifier as Identifier
from .project import DatagenProject as DatagenProject, WritableResource as WritableResource
from .providers import (
    ASSET_CATEGORIES as ASSET_CATEGORIES, DATA_REGISTRIES as DATA_REGISTRIES,
    TAG_REGISTRIES as TAG_REGISTRIES, BinaryResource as BinaryResource,
    TextResource as TextResource, VanillaProvider as VanillaProvider,
    ServerDataProvider as ServerDataProvider, ClientAssetProvider as ClientAssetProvider,
    DevelopmentProvider as DevelopmentProvider, ReportProvider as ReportProvider,
    VanillaDatagen as VanillaDatagen,
)
from .resources import Resource as Resource, asset_resource as asset_resource, data_resource as data_resource
from .nbt import (parse_snbt as parse_snbt, serialize_snbt as serialize_snbt, read_nbt as read_nbt, nbt_bytes as nbt_bytes, write_nbt as write_nbt, convert_nbt_to_snbt as convert_nbt_to_snbt, convert_snbt_to_nbt as convert_snbt_to_nbt)
from .neoforge import NeoForgeDataProvider as NeoForgeDataProvider, NeoForgeDatagen as NeoForgeDatagen
from .packs import DataPack as DataPack, ResourcePack as ResourcePack
from .validation import (
    PackType as PackType, ValidationIssue as ValidationIssue,
    ValidationResult as ValidationResult, infer_pack_type as infer_pack_type,
    validate_pack as validate_pack,
)
from .packaging import PackValidationError as PackValidationError, package_pack as package_pack
from .loot import CompositeLootEntry as CompositeLootEntry, LootEntry as LootEntry, LootPool as LootPool, LootTable as LootTable
from .loot_components import (BinomialNumber as BinomialNumber, ConstantNumber as ConstantNumber, EnchantmentLevelNumber as EnchantmentLevelNumber, LootCondition as LootCondition, LootFunction as LootFunction, NumberProvider as NumberProvider, ScoreNumber as ScoreNumber, StorageNumber as StorageNumber, UniformNumber as UniformNumber)
from .advancements import Advancement as Advancement, AdvancementDisplay as AdvancementDisplay
from .advancement_components import AdvancementCriterion as AdvancementCriterion, AdvancementRewards as AdvancementRewards, AdvancementTrigger as AdvancementTrigger
from .asset_components import (BlockState as BlockState, Model as Model, ModelElement as ModelElement, ModelFace as ModelFace)
from .sound_components import SoundDefinitions as SoundDefinitions, SoundEntry as SoundEntry, SoundEvent as SoundEvent
from .worldgen import (Biome as Biome, ConfiguredCarver as ConfiguredCarver, ConfiguredFeature as ConfiguredFeature, NoiseSettings as NoiseSettings, PlacedFeature as PlacedFeature, Structure as Structure, StructureSet as StructureSet)
from .recipes import (
    CookingRecipe as CookingRecipe, Ingredient as Ingredient, ItemStack as ItemStack,
    ShapedRecipe as ShapedRecipe, ShapelessRecipe as ShapelessRecipe,
    SmithingTransformRecipe as SmithingTransformRecipe, StonecuttingRecipe as StonecuttingRecipe,
)
__all__: list[str]
