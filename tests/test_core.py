from pathlib import Path

import pytest

from mc_datagen_py import DatagenProject, Identifier, data_resource


def test_identifier_parses_explicit_and_default_namespace():
    assert str(Identifier.parse("example:blocks/test")) == "example:blocks/test"
    assert str(Identifier.parse("blocks/test", default_namespace="example")) == "example:blocks/test"


@pytest.mark.parametrize("value", ["", ":path", "namespace:", "bad namespace:path", "a:b:c", "a:../secret"])
def test_identifier_rejects_invalid_values(value):
    with pytest.raises(ValueError):
        Identifier.parse(value)


def test_data_resource_uses_datapack_layout():
    resource = data_resource(
        "example:recipes/test",
        "recipe",
        {"type": "minecraft:crafting_shapeless"},
        default_namespace="fallback",
    )
    assert resource.path == Path("data/example/recipe/recipes/test.json")


def test_project_writes_registered_resources(tmp_path):
    project = DatagenProject(tmp_path, namespace="example")
    resource = data_resource(
        "example:test",
        "recipe",
        {"type": "minecraft:crafting_shapeless"},
        default_namespace=project.namespace,
    )

    project.add(resource)
    written = project.generate()

    assert written == (tmp_path / "data/example/recipe/test.json",)
    assert written[0].is_file()
    assert '"type": "minecraft:crafting_shapeless"' in written[0].read_text(encoding="utf-8")


def test_project_rejects_duplicate_resource_paths(tmp_path):
    project = DatagenProject(tmp_path, namespace="example")
    resource = data_resource(
        "example:test", "recipe", {}, default_namespace=project.namespace
    )
    project.add(resource)

    with pytest.raises(ValueError, match="same path"):
        project.add(resource)
