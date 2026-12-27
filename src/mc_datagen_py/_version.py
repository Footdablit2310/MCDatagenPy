"""Version metadata derived from the distribution's pyproject.toml version."""

from __future__ import annotations

from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
import tomllib


def _read_version() -> str:
    """Read the installed distribution version, falling back to the source pyproject."""
    try:
        return version("mc-datagen-py")
    except PackageNotFoundError:
        pyproject = Path(__file__).resolve().parents[2] / "pyproject.toml"
        with pyproject.open("rb") as stream:
            return tomllib.load(stream)["project"]["version"]


__version__ = _read_version()
_parts = __version__.split(".")
if len(_parts) != 6 or not all(part.isdigit() for part in _parts):
    raise RuntimeError(
        "MCDatagenPy version must use six numeric components: "
        "<Minecraft major>.<minor>.<patch>.<project major>.<minor>.<patch>"
    )

MINECRAFT_VERSION = ".".join(_parts[:3])
PROJECT_VERSION = ".".join(_parts[3:])
