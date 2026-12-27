# Versioning and releases

MCDatagenPy uses a six-component version format:

```text
<Minecraft major>.<Minecraft minor>.<Minecraft patch>.<project major>.<project minor>.<project patch>
```

For example, `1.21.1.0.1.1` means Minecraft 1.21.1 and MCDatagenPy 0.1.1.

## Single source of truth

The version is defined exactly once: the static `[project].version` field in `pyproject.toml`.

```toml
[project]
name = "mc-datagen-py"
version = "1.21.1.0.1.1"
```

Do not create or update a separate `VERSION` file, GitHub variable, or hard-coded package version. The `_version.py` module reads the installed distribution metadata; when running directly from a source checkout without installed metadata, it reads `pyproject.toml`. It derives `MINECRAFT_VERSION` and `PROJECT_VERSION` by splitting the six components.

The validation workflow reads the version from `pyproject.toml`, checks its six-component format, and verifies that the installed/build metadata reports the same value. Setuptools reads the static project version directly from `pyproject.toml` when building distributions.

To release a new version, change only `[project].version` in `pyproject.toml`. The normal validation workflow then checks the package metadata and built distributions against that source.

## Workflows

- **Validate** runs automatically for pushes and pull requests. It tests Python 3.11, 3.12, and 3.13, verifies version metadata, runs pytest, builds source/wheel distributions, and checks distribution metadata.
- **Build wheel** is manually dispatched and stores the wheel as a workflow artifact.
- **Publish to PyPI** is manually dispatched and uses PyPI Trusted Publishing.

Publishing is intentionally not triggered automatically by every push. Create and verify a release deliberately before running the publish workflow.
