from pathlib import Path
from .providers import ClientAssetProvider, ServerDataProvider
from .neoforge import NeoForgeDataProvider

class _Pack:
    project: object
    datagen: object
    pack_format: int
    description: str
    supported_formats: dict[str, int] | None
    _metadata: object
    def __init__(self, output: str | Path, *, namespace: str, pack_format: int, description: str = ..., supported_formats: dict[str, int] | None = ...) -> None: ...
    def generate(self) -> tuple[Path, ...]: ...
    def package(self, destination: str | Path, *, generate: bool = ...) -> Path: ...

class DataPack(_Pack):
    @property
    def server(self) -> ServerDataProvider: ...
    @property
    def neoforge(self) -> NeoForgeDataProvider: ...

class ResourcePack(_Pack):
    @property
    def client(self) -> ClientAssetProvider: ...
    def generate(self) -> tuple[Path, ...]: ...
