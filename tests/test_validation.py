from pathlib import Path

import pytest

from mc_datagen_py import DatagenProject, Resource


def test_project_preflight_validation_checks_json_serialization(tmp_path):
    project = DatagenProject(tmp_path, namespace="example")
    project.add(Resource(Path("data/example/recipe/bad.json"), {"value": object()}))
    with pytest.raises(TypeError):
        project.validate()


def test_project_validation_returns_registered_paths(tmp_path):
    project = DatagenProject(tmp_path, namespace="example")
    resource = Resource(Path("data/example/recipe/good.json"), {"type": "minecraft:test"})
    project.add(resource)
    assert project.validate() == (resource.path,)


def test_project_rejects_non_finite_json_numbers(tmp_path):
    project = DatagenProject(tmp_path, namespace="example")
    project.add(Resource(Path("data/example/recipe/non_finite.json"), {"value": float("nan")}))
    with pytest.raises(ValueError, match="Out of range float"):
        project.validate()


@pytest.mark.parametrize("namespace", ["", "BadNamespace", "bad namespace", "../escape"])
def test_project_rejects_invalid_default_namespaces(tmp_path, namespace):
    with pytest.raises(ValueError):
        DatagenProject(tmp_path, namespace=namespace)


def test_project_rejects_boolean_pack_format(tmp_path):
    with pytest.raises(ValueError, match="positive integer"):
        DatagenProject(tmp_path, namespace="example", pack_format=True)


def test_project_rejects_file_directory_path_conflicts(tmp_path):
    project = DatagenProject(tmp_path, namespace="example")
    project.add(Resource(Path("data/example/a.json"), {}))
    with pytest.raises(ValueError, match="conflicts"):
        project.add(Resource(Path("data/example/a.json/child.json"), {}))
