"""Type declarations for standalone pack facades."""
from pathlib import Path
from typing import Literal
from .project import DatagenProject
from .providers import ClientAssetProvider, ServerDataProvider, TextResource, VanillaDatagen
from .neoforge import NeoForgeDataProvider

class _Pack:
    _pack_type: Literal["datapack", "resourcepack"]
    project: DatagenProject
    datagen: VanillaDatagen
    pack_format: int
    description: str
    supported_formats: dict[str, int] | None
    _metadata: TextResource | None
    def __init__(self, output: str | Path, *, namespace: str, pack_format: int, description: str = ..., supported_formats: dict[str, int] | None = ...) -> None: ...
    def generate(self) -> tuple[Path, ...]: ...
    def package(self, destination: str | Path, *, generate: bool = ...) -> Path: ...

class DataPack(_Pack):
    _pack_type: str
    @property
    def server(self) -> ServerDataProvider: ...
    @property
    def neoforge(self) -> NeoForgeDataProvider: ...

class ResourcePack(_Pack):
    _pack_type: str
    @property
    def client(self) -> ClientAssetProvider: ...
    def generate(self) -> tuple[Path, ...]: ...
