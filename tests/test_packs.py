from pathlib import Path
from zipfile import ZipFile

import pytest

from mc_datagen_py import DataPack, ResourcePack


def test_datapack_generates_metadata_and_packages(tmp_path):
    pack = DataPack(tmp_path / "pack", namespace="example",
                    pack_format=48, description="Example datapack")
    pack.server.function("example:load", "say loaded")
    outputs = pack.generate()
    assert tmp_path / "pack" / "pack.mcmeta" in outputs
    archive = pack.package(tmp_path / "example.zip", generate=False)
    with ZipFile(archive) as bundle:
        assert "pack.mcmeta" in bundle.namelist()
        assert "data/example/function/load.mcfunction" in bundle.namelist()


def test_resourcepack_uses_client_metadata(tmp_path):
    pack = ResourcePack(tmp_path / "resources", namespace="example",
                        pack_format=34, description="Example resources")
    pack.client.translations("en_us", {"item.example.test": "Test"})
    pack.generate()
    metadata = (tmp_path / "resources" / "pack.mcmeta").read_text()
    assert '"pack_format": 34' in metadata
    assert (tmp_path / "resources" / "assets/example/lang/en_us.json").exists()


def test_pack_requires_positive_format(tmp_path):
    with pytest.raises(ValueError, match="pack_format"):
        DataPack(tmp_path, namespace="example", pack_format=0)
