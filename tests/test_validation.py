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
