"""ZIP packaging for existing Minecraft datapack and resource-pack folders."""

from __future__ import annotations

import os
from pathlib import Path
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile

from .validation import PackType, ValidationResult, validate_pack


class PackValidationError(ValueError):
    """Raised when validation prevents pack packaging."""

    def __init__(self, result: ValidationResult, *, strict: bool = False) -> None:
        self.result = result
        self.strict = strict
        super().__init__(
            f"Pack validation failed with {len(result.errors)} error(s)"
            + (f" and {len(result.warnings)} warning(s)." if strict else ".")
        )


def package_pack(
    source: str | Path,
    destination: str | Path,
    *,
    pack_type: PackType,
    validate: bool = True,
    strict: bool = False,
    overwrite: bool = False,
) -> Path:
    """Package an existing pack directory without generating or changing files."""
    root = Path(source).expanduser().resolve()
    archive = Path(destination).expanduser().resolve()
    if not root.is_dir():
        raise NotADirectoryError(f"Pack source is not a directory: {root}")
    if archive == root or root in archive.parents:
        raise ValueError("The output archive must be outside the pack source directory.")
    if archive.exists() and not overwrite:
        raise FileExistsError(f"Archive already exists (use --overwrite): {archive}")

    if validate:
        result = validate_pack(root, pack_type=pack_type)
        if not result.succeeds(strict=strict):
            raise PackValidationError(result, strict=strict)

    resource_dir = root / ("data" if pack_type == "datapack" else "assets")
    if resource_dir.is_symlink() or not resource_dir.is_dir():
        raise FileNotFoundError(f"Pack resource directory is missing or is a symbolic link: {resource_dir}")

    metadata = root / "pack.mcmeta"
    if metadata.is_symlink():
        raise ValueError("pack.mcmeta must not be a symbolic link.")
    files = [metadata, *sorted(resource_dir.rglob("*"))]
    icon = root / "pack.png"
    if icon.is_file():
        files.append(icon)
    files = [
        path for path in files
        if path.is_file() and not path.is_symlink()
        and path.resolve() != archive
    ]

    archive.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary_name = tempfile.mkstemp(
        prefix=f".{archive.name}.", suffix=".tmp", dir=archive.parent
    )
    os.close(fd)
    temporary = Path(temporary_name)
    try:
        with ZipFile(temporary, "w", compression=ZIP_DEFLATED) as bundle:
            for path in files:
                bundle.write(path, path.relative_to(root).as_posix())
        if archive.exists() and not overwrite:
            raise FileExistsError(f"Archive already exists (use --overwrite): {archive}")
        os.replace(temporary, archive)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise
    return archive
