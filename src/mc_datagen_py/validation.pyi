"""Static Minecraft pack validation declarations."""
from pathlib import Path
from typing import Literal

PackType = Literal["datapack", "resourcepack"]

class ValidationIssue:
    def __init__(
        self, severity: Literal["error", "warning"], path: str,
        message: str, json_path: str | None = ...,
    ) -> None: ...
    severity: Literal["error", "warning"]
    path: str
    message: str
    json_path: str | None
    def to_dict(self) -> dict[str, str]: ...

class ValidationResult:
    def __init__(
        self, root: Path, pack_type: PackType, issues: tuple[ValidationIssue, ...],
    ) -> None: ...
    root: Path
    pack_type: PackType
    issues: tuple[ValidationIssue, ...]
    @property
    def errors(self) -> tuple[ValidationIssue, ...]: ...
    @property
    def warnings(self) -> tuple[ValidationIssue, ...]: ...
    @property
    def ok(self) -> bool: ...
    def succeeds(self, *, strict: bool = ...) -> bool: ...
    def to_dict(self) -> dict[str, object]: ...

def infer_pack_type(root: str | Path) -> PackType: ...
def validate_pack(root: str | Path, *, pack_type: PackType | Literal["auto"] = ...) -> ValidationResult: ...
