"""ZIP pack packaging declarations."""
from pathlib import Path
from .validation import PackType, ValidationResult

class PackValidationError(ValueError):
    result: ValidationResult
    strict: bool

def package_pack(
    source: str | Path,
    destination: str | Path,
    *,
    pack_type: PackType,
    validate: bool = ...,
    strict: bool = ...,
    overwrite: bool = ...,
) -> Path: ...
