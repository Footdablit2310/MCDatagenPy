import ast
from pathlib import Path

import mc_datagen_py
from mc_datagen_py import (
    ASSET_CATEGORIES,
    DATA_REGISTRIES,
    TAG_REGISTRIES,
    ClientAssetProvider,
    NeoForgeDataProvider,
    ServerDataProvider,
)


def test_removed_generation_areas_are_not_exposed():
    assert hasattr(mc_datagen_py, "BlockState")
    assert hasattr(mc_datagen_py, "BlockStateVariant")
    assert not hasattr(mc_datagen_py, "Biome")
    assert not hasattr(mc_datagen_py, "ConfiguredFeature")
    assert hasattr(ClientAssetProvider, "blockstate")
    assert not hasattr(ServerDataProvider, "biome")
    assert not hasattr(ServerDataProvider, "configured_feature")
    assert not hasattr(NeoForgeDataProvider, "biome_modifier")
    assert "blockstates" not in ASSET_CATEGORIES
    assert all("worldgen" not in registry for registry in DATA_REGISTRIES)
    assert all("worldgen" not in registry for registry in TAG_REGISTRIES)


def test_every_runtime_module_has_a_stub():
    package = Path(mc_datagen_py.__file__).parent
    modules = [path for path in package.glob("*.py") if path.name != "__main__.py"]
    missing = [path.name for path in modules if not path.with_suffix(".pyi").is_file()]
    assert not missing, f"Missing type stubs: {missing}"


def test_all_stub_files_are_valid_python_syntax():
    package = Path(mc_datagen_py.__file__).parent
    for stub in package.glob("*.pyi"):
        ast.parse(stub.read_text(encoding="utf-8"), filename=str(stub))
