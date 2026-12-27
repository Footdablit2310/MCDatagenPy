"""Static validation for generated Minecraft packs."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import json
from pathlib import Path
import re
from typing import Literal

PackType = Literal["datapack", "resourcepack"]
_NAMESPACE = re.compile(r"^[a-z0-9_.-]+$")


@dataclass(frozen=True, slots=True)
class ValidationIssue:
    severity: Literal["error", "warning"]
    path: str
    message: str
    json_path: str | None = None

    def to_dict(self) -> dict[str, str]:
        result = asdict(self)
        return {key: value for key, value in result.items() if value is not None}


@dataclass(frozen=True, slots=True)
class ValidationResult:
    root: Path
    pack_type: PackType
    issues: tuple[ValidationIssue, ...]

    @property
    def errors(self) -> tuple[ValidationIssue, ...]:
        return tuple(issue for issue in self.issues if issue.severity == "error")

    @property
    def warnings(self) -> tuple[ValidationIssue, ...]:
        return tuple(issue for issue in self.issues if issue.severity == "warning")

    @property
    def ok(self) -> bool:
        return not self.errors

    def succeeds(self, *, strict: bool = False) -> bool:
        return self.ok and (not strict or not self.warnings)

    def to_dict(self) -> dict[str, object]:
        return {
            "root": str(self.root),
            "type": self.pack_type,
            "ok": self.ok,
            "errors": len(self.errors),
            "warnings": len(self.warnings),
            "issues": [issue.to_dict() for issue in self.issues],
        }


def infer_pack_type(root: str | Path) -> PackType:
    """Infer a pack type from its top-level resource directory."""
    directory = Path(root)
    has_data = (directory / "data").is_dir()
    has_assets = (directory / "assets").is_dir()
    if has_data and has_assets:
        raise ValueError("Both data/ and assets/ exist; specify --type explicitly.")
    if has_data:
        return "datapack"
    if has_assets:
        return "resourcepack"
    raise ValueError("Could not infer pack type: expected a data/ or assets/ directory.")


def validate_pack(
    root: str | Path,
    *,
    pack_type: PackType | Literal["auto"] = "auto",
) -> ValidationResult:
    """Validate metadata, layout, JSON syntax, and basic datapack tag structure.

    This is a static validator. It does not load Minecraft registries or run
    Minecraft's codecs, and therefore cannot prove runtime compatibility.
    """
    directory = Path(root).expanduser()
    if pack_type == "auto":
        selected_type = infer_pack_type(directory)
    elif pack_type in ("datapack", "resourcepack"):
        selected_type = pack_type
    else:
        raise ValueError(f"Unsupported pack type: {pack_type!r}")

    issues: list[ValidationIssue] = []

    def issue(severity: Literal["error", "warning"], path: Path | str,
              message: str, json_path: str | None = None) -> None:
        try:
            display = Path(path).relative_to(directory).as_posix()
        except (ValueError, TypeError):
            display = str(path)
        issues.append(ValidationIssue(severity, display, message, json_path))

    if not directory.exists():
        issue("error", ".", "Pack directory does not exist.")
        return ValidationResult(directory, selected_type, tuple(issues))
    if not directory.is_dir():
        issue("error", ".", "Pack path is not a directory.")
        return ValidationResult(directory, selected_type, tuple(issues))

    metadata = directory / "pack.mcmeta"
    if metadata.is_symlink():
        issue("error", metadata, "pack.mcmeta must not be a symbolic link.")
    elif not metadata.is_file():
        issue("error", metadata, "Required pack.mcmeta file is missing.")
    else:
        try:
            document = json.loads(metadata.read_text(encoding="utf-8"))
            if not isinstance(document, dict):
                issue("error", metadata, "Top-level metadata must be a JSON object.", "$")
            else:
                pack = document.get("pack")
                if not isinstance(pack, dict):
                    issue("error", metadata, "Missing or invalid 'pack' object.", "$.pack")
                else:
                    pack_format = pack.get("pack_format")
                    if isinstance(pack_format, bool) or not isinstance(pack_format, int) or pack_format < 1:
                        issue("error", metadata, "'pack_format' must be a positive integer.", "$.pack.pack_format")
                    if "description" not in pack:
                        issue("error", metadata, "Missing pack description.", "$.pack.description")
        except UnicodeDecodeError as exc:
            issue("error", metadata, f"Metadata is not valid UTF-8: {exc}.")
        except json.JSONDecodeError as exc:
            issue("error", metadata, f"Invalid JSON at line {exc.lineno}, column {exc.colno}: {exc.msg}.")

    resource_dir = directory / ("data" if selected_type == "datapack" else "assets")
    if resource_dir.is_symlink():
        issue("error", resource_dir, "The pack resource directory must not be a symbolic link.")
        return ValidationResult(directory, selected_type, tuple(issues))
    if not resource_dir.is_dir():
        issue("error", resource_dir, f"Required {resource_dir.name}/ directory is missing.")
        return ValidationResult(directory, selected_type, tuple(issues))

    for namespace_dir in sorted(resource_dir.iterdir()):
        if namespace_dir.is_symlink():
            issue("error", namespace_dir, "Symbolic links are not allowed in pack resources.")
            continue
        if not namespace_dir.is_dir():
            issue("warning", namespace_dir, "Expected a namespace directory.")
            continue
        if not _NAMESPACE.fullmatch(namespace_dir.name):
            issue("error", namespace_dir, f"Invalid namespace name: {namespace_dir.name!r}.")

    for path in sorted(resource_dir.rglob("*")):
        if path.is_symlink():
            issue("error", path, "Symbolic links are not allowed in pack resources.")
            continue
        if not path.is_file() or path.suffix.lower() != ".json":
            continue
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except UnicodeDecodeError as exc:
            issue("error", path, f"File is not valid UTF-8: {exc}.")
            continue
        except json.JSONDecodeError as exc:
            issue("error", path, f"Invalid JSON at line {exc.lineno}, column {exc.colno}: {exc.msg}.")
            continue

        if selected_type == "datapack" and "tags" in path.parts:
            if not isinstance(payload, dict):
                issue("error", path, "Tag file must contain a JSON object.", "$")
                continue
            if "replace" in payload and not isinstance(payload["replace"], bool):
                issue("error", path, "'replace' must be a boolean.", "$.replace")
            values = payload.get("values")
            if not isinstance(values, list):
                issue("error", path, "Tag file must contain a 'values' array.", "$.values")
            else:
                for index, value in enumerate(values):
                    if not isinstance(value, (str, dict)):
                        issue("error", path, "Tag values must be identifiers or entry objects.",
                              f"$.values[{index}]")

    return ValidationResult(directory, selected_type, tuple(issues))
