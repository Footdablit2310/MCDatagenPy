"""Pythonic Minecraft data generation."""

from ._version import MINECRAFT_VERSION, PROJECT_VERSION, __version__
from .identifiers import Identifier
from .project import DatagenProject
from .resources import Resource, asset_resource, data_resource

__all__ = [
    "MINECRAFT_VERSION",
    "PROJECT_VERSION",
    "DatagenProject",
    "Identifier",
    "Resource",
    "__version__",
    "asset_resource",
    "data_resource",
]
