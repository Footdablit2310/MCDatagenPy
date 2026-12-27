"""High-level standalone datapack and resource-pack interfaces."""
from __future__ import annotations

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from .project import DatagenProject
from .providers import VanillaDatagen


class _Pack:
    """Shared high-level pack facade."""

    def __init__(self, output: str | Path, *, namespace: str,
                 pack_format: int, description: str = "Generated with MCDatagenPy",
                 supported_formats: dict[str, int] | None = None) -> None:
        if pack_format < 1:
            raise ValueError("pack_format must be positive.")
        self.project = DatagenProject(
            output, namespace=namespace, pack_format=pack_format,
            description=description,
        )
        self.datagen = VanillaDatagen(self.project)
        self.pack_format = pack_format
        self.description = description
        self.supported_formats = supported_formats
        self._metadata = None

    def generate(self) -> tuple[Path, ...]:
        """Write all resources, including pack.mcmeta."""
        if self._metadata is None:
            self._metadata = self.datagen.server.pack_metadata(
                pack_format=self.pack_format,
                description=self.description,
                supported_formats=self.supported_formats,
            )
        return self.project.generate()

    def package(self, destination: str | Path, *, generate: bool = True) -> Path:
        """Create a distributable ZIP after generating the pack."""
        if generate:
            self.generate()
        elif self._metadata is None:
            raise RuntimeError("Call generate() before packaging with generate=False.")
        archive = Path(destination)
        archive.parent.mkdir(parents=True, exist_ok=True)
        with ZipFile(archive, "w", compression=ZIP_DEFLATED) as bundle:
            for file in sorted(self.project.output.rglob("*")):
                if file.is_file() and file.resolve() != archive.resolve():
                    bundle.write(file, file.relative_to(self.project.output).as_posix())
        return archive


class DataPack(_Pack):
    """Standalone vanilla datapack with Python-generated pack.mcmeta."""

    @property
    def server(self):
        return self.datagen.server

    @property
    def neoforge(self):
        from .neoforge import NeoForgeDataProvider
        if not hasattr(self, "_neoforge"):
            self._neoforge = NeoForgeDataProvider(self.project)
        return self._neoforge


class ResourcePack(_Pack):
    """Standalone resource pack with Python-generated pack.mcmeta."""

    @property
    def client(self):
        return self.datagen.client

    def generate(self) -> tuple[Path, ...]:
        if self._metadata is None:
            self._metadata = self.datagen.client.pack_metadata(
                pack_format=self.pack_format,
                description=self.description,
                supported_formats=self.supported_formats,
            )
        return self.project.generate()
