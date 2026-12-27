from __future__ import annotations

import json
from pathlib import Path
from zipfile import ZipFile

import pytest

from mc_datagen_py.cli import main
from mc_datagen_py.packaging import PackValidationError, package_pack
from mc_datagen_py.validation import infer_pack_type, validate_pack


def make_datapack(root: Path) -> Path:
    (root / "data/example/function").mkdir(parents=True)
    (root / "pack.mcmeta").write_text(
        json.dumps({"pack": {"pack_format": 48, "description": "Test"}}),
        encoding="utf-8",
    )
    (root / "data/example/function/load.json").write_text('{"values":[]}', encoding="utf-8")
    (root / "data/example/function/load.mcfunction").write_text("say loaded\n", encoding="utf-8")
    return root


def make_resourcepack(root: Path) -> Path:
    (root / "assets/example/lang").mkdir(parents=True)
    (root / "pack.mcmeta").write_text(
        json.dumps({"pack": {"pack_format": 34, "description": "Test"}}),
        encoding="utf-8",
    )
    (root / "assets/example/lang/en_us.json").write_text(
        '{"item.example.test":"Test"}', encoding="utf-8"
    )
    return root


def test_infer_pack_type(tmp_path):
    datapack = make_datapack(tmp_path / "data-pack")
    resourcepack = make_resourcepack(tmp_path / "resource-pack")
    assert infer_pack_type(datapack) == "datapack"
    assert infer_pack_type(resourcepack) == "resourcepack"


def test_infer_pack_type_requires_explicit_choice_for_combined_mod_resources(tmp_path):
    make_datapack(tmp_path)
    (tmp_path / "assets/example").mkdir(parents=True)
    with pytest.raises(ValueError, match="specify --type"):
        infer_pack_type(tmp_path)


def test_validate_reports_json_syntax_and_json_path(tmp_path):
    root = make_datapack(tmp_path / "pack")
    bad_file = root / "data/example/broken.json"
    bad_file.write_text('{"broken":', encoding="utf-8")
    result = validate_pack(root)
    assert not result.ok
    assert any("Invalid JSON" in item.message for item in result.errors)
    assert any(item.path == "data/example/broken.json" for item in result.errors)


def test_validate_checks_tag_structure(tmp_path):
    root = make_datapack(tmp_path / "pack")
    tag = root / "data/example/tags/item/test.json"
    tag.parent.mkdir(parents=True)
    tag.write_text('{"replace":"no","values":[7]}', encoding="utf-8")
    result = validate_pack(root)
    assert sum("replace" in item.message for item in result.errors) == 1
    assert sum("Tag values" in item.message for item in result.errors) == 1


def test_strict_validation_fails_on_warnings(tmp_path):
    root = make_datapack(tmp_path / "pack")
    (root / "data/README.txt").write_text("unexpected root file", encoding="utf-8")
    result = validate_pack(root)
    assert result.ok
    assert result.warnings
    assert not result.succeeds(strict=True)


def test_package_writes_pack_contents_at_zip_root_and_preserves_source(tmp_path):
    root = make_datapack(tmp_path / "pack")
    source_files = {path.relative_to(root): path.read_bytes()
                    for path in root.rglob("*") if path.is_file()}
    archive = package_pack(root, tmp_path / "dist/test.zip", pack_type="datapack")
    with ZipFile(archive) as bundle:
        assert "pack.mcmeta" in bundle.namelist()
        assert "data/example/function/load.mcfunction" in bundle.namelist()
        assert all(not name.startswith("pack/") for name in bundle.namelist())
    assert {path.relative_to(root): path.read_bytes()
            for path in root.rglob("*") if path.is_file()} == source_files


def test_package_rejects_existing_archive_without_overwrite(tmp_path):
    root = make_datapack(tmp_path / "pack")
    archive = tmp_path / "pack.zip"
    archive.write_text("keep", encoding="utf-8")
    with pytest.raises(FileExistsError, match="--overwrite"):
        package_pack(root, archive, pack_type="datapack")
    assert archive.read_text(encoding="utf-8") == "keep"


def test_package_rejects_archive_inside_source(tmp_path):
    root = make_datapack(tmp_path / "pack")
    with pytest.raises(ValueError, match="outside"):
        package_pack(root, root / "output.zip", pack_type="datapack")


def test_package_validation_failure_is_reported(tmp_path):
    root = make_datapack(tmp_path / "pack")
    (root / "data/example/bad.json").write_text("{", encoding="utf-8")
    with pytest.raises(PackValidationError):
        package_pack(root, tmp_path / "bad.zip", pack_type="datapack")


def test_cli_validate_json_output(tmp_path, capsys):
    root = make_datapack(tmp_path / "pack")
    assert main(["validate", str(root), "--format", "json"]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["type"] == "datapack"
    assert report["ok"] is True


def test_cli_package_infers_resourcepack_and_honors_output(tmp_path, capsys):
    root = make_resourcepack(tmp_path / "resources")
    destination = tmp_path / "dist" / "resources.zip"
    assert main(["package", str(root), "--output", str(destination)]) == 0
    assert destination.is_file()
    assert "Packaged resourcepack" in capsys.readouterr().out


def test_cli_reports_ambiguous_pack_type(tmp_path, capsys):
    make_datapack(tmp_path)
    (tmp_path / "assets/example").mkdir(parents=True)
    assert main(["validate", str(tmp_path)]) == 2
    assert "specify --type" in capsys.readouterr().err
