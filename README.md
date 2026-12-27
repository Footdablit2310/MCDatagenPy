# MCDatagenPy

Pythonic Minecraft datapack and resource-pack generation.

MCDatagenPy aims to provide the capabilities of Minecraft's vanilla data
generation system through a clean Python API. The project is being built
from scratch; this initial release establishes the resource model and project
foundation before individual vanilla providers are implemented.

## Versioning

Versions use the format `MCver.Projectver`.

- `1.21.1`: supported Minecraft version.
- `0.1.0`: MCDatagenPy project version.

The initial version is **`1.21.1.0.1.0`**.

## Installation

Development installation:

```bash
python -m pip install -e .
```

## Initial API

```python
from mc_datagen_py import DatagenProject, data_resource

project = DatagenProject("generated", namespace="example")

project.add(
    data_resource(
        "example:example_recipe",
        "recipe",
        {
            "type": "minecraft:crafting_shapeless",
            "ingredients": [{"item": "minecraft:iron_ingot"}],
            "result": {"id": "minecraft:iron_nugget", "count": 9},
        },
        default_namespace=project.namespace,
    )
)

project.generate()
```

This foundation currently provides validated identifiers, safe resource paths,
JSON serialization, collision detection, and project output. It does **not**
yet claim full vanilla datagen coverage. Providers and typed Python APIs for
vanilla resource types will be added incrementally and tested against the
Minecraft 1.21.1 formats.

## Development

```bash
python -m pip install -e ".[dev]"
python -m pytest
```

## License

MIT
