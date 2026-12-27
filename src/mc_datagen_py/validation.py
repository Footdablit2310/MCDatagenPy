"""Static validation for generated Minecraft packs."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import json
from pathlib import Path
import re
from typing import Literal

PackType = Literal["datapack", "resourcepack"]
_NAMESPACE = re.compile(r"^[a-z0-9_.-]+$")

_TEXTURE_EXTENSIONS = (".png",)


def _reject_json_constant(value: str) -> None:
    raise ValueError(f"Non-standard JSON constant: {value}")


def _resource_location(value: str) -> tuple[str, str] | None:
    if ":" in value:
        namespace, path = value.split(":", 1)
    else:
        namespace, path = "minecraft", value
    if not namespace or not path or not re.fullmatch(r"[a-z0-9_.-]+", namespace):
        return None
    parts = path.split("/")
    if (
        not re.fullmatch(r"[a-z0-9/._-]+", path)
        or path.startswith("/")
        or path.endswith("/")
        or any(part in {"", ".", ".."} for part in parts)
    ):
        return None
    return namespace, path


def _model_references(payload: object) -> tuple[list[str], list[str]]:
    parents: list[str] = []
    textures: list[str] = []
    if not isinstance(payload, dict):
        return parents, textures
    parent = payload.get("parent")
    if isinstance(parent, str):
        parents.append(parent)
    texture_map = payload.get("textures")
    if isinstance(texture_map, dict):
        textures.extend(value for value in texture_map.values() if isinstance(value, str))
    return parents, textures


def _blockstate_models(payload: object) -> list[str]:
    found: list[str] = []
    def visit(value: object) -> None:
        if isinstance(value, dict):
            model = value.get("model")
            if isinstance(model, str):
                found.append(model)
            for child in value.values():
                visit(child)
        elif isinstance(value, list):
            for child in value:
                visit(child)
    visit(payload)
    return found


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
            document = json.loads(metadata.read_text(encoding="utf-8"), parse_constant=_reject_json_constant)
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
        except ValueError as exc:
            issue("error", metadata, f"Invalid JSON: {exc}.")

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

    known_namespaces = {
        child.name for child in resource_dir.iterdir()
        if child.is_dir() and not child.is_symlink()
    }

    def check_model_reference(reference: str, source: Path, *, texture: bool = False) -> None:
        if texture and reference.startswith("#"):
            return
        parsed = _resource_location(reference)
        if parsed is None:
            issue("error", source, f"Invalid {'texture' if texture else 'model'} resource location: {reference!r}.")
            return
        namespace, resource_path = parsed
        if namespace not in known_namespaces:
            return
        if texture:
            target = resource_dir / namespace / "textures" / f"{resource_path}.png"
        else:
            target = resource_dir / namespace / "models" / f"{resource_path}.json"
        if not target.is_file():
            issue("warning", source, f"Referenced {'texture' if texture else 'model'} is not present in this pack: {reference!r}.")

    for path in sorted(resource_dir.rglob("*")):
        if path.is_symlink():
            issue("error", path, "Symbolic links are not allowed in pack resources.")
            continue
        if not path.is_file() or path.suffix.lower() != ".json":
            continue
        try:
            payload = json.loads(path.read_text(encoding="utf-8"), parse_constant=_reject_json_constant)
        except UnicodeDecodeError as exc:
            issue("error", path, f"File is not valid UTF-8: {exc}.")
            continue
        except json.JSONDecodeError as exc:
            issue("error", path, f"Invalid JSON at line {exc.lineno}, column {exc.colno}: {exc.msg}.")
            continue
        except ValueError as exc:
            issue("error", path, f"Invalid JSON: {exc}.")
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
                    if isinstance(value, str):
                        identifier = value
                    elif isinstance(value, dict):
                        identifier = value.get("id")
                        if not isinstance(identifier, str):
                            issue("error", path, "Tag entry objects require a string 'id'.",
                                  f"$.values[{index}].id")
                            continue
                        if "required" in value and not isinstance(value["required"], bool):
                            issue("error", path, "'required' must be a boolean.",
                                  f"$.values[{index}].required")
                    else:
                        issue("error", path, "Tag values must be identifiers or entry objects.",
                              f"$.values[{index}]")
                        continue
                    if not isinstance(identifier, str) or _resource_location(identifier.removeprefix("#")) is None:
                        issue("error", path, "Tag entry has an invalid resource location.",
                              f"$.values[{index}]")

        if selected_type == "resourcepack":
            relative = path.relative_to(resource_dir)
            if "blockstates" in relative.parts and path.suffix == ".json":
                for reference in _blockstate_models(payload):
                    check_model_reference(reference, path)
            elif "models" in relative.parts:
                parents, textures = _model_references(payload)
                for reference in parents:
                    if not reference.startswith("builtin/"):
                        check_model_reference(reference, path)
                for reference in textures:
                    check_model_reference(reference, path, texture=True)
            if path.name == "sounds.json":
                if not isinstance(payload, dict):
                    issue("error", path, "Sound definitions must contain a JSON object.", "$")
                    continue
                sound_namespace = relative.parent.name
                for event_name, definition in payload.items():
                    if not isinstance(event_name, str) or not event_name or ":" in event_name or not isinstance(definition, dict):
                        issue("error", path, "Each sound event must have an unqualified name and map to a JSON object.")
                        continue
                    if "replace" in definition and not isinstance(definition["replace"], bool):
                        issue("error", path, f"Sound event {event_name!r} 'replace' must be a boolean.")
                    if "subtitle" in definition and not isinstance(definition["subtitle"], str):
                        issue("error", path, f"Sound event {event_name!r} 'subtitle' must be a string.")
                    if "sounds" not in definition:
                        continue
                    sounds = definition["sounds"]
                    if not isinstance(sounds, list):
                        issue("error", path, f"Sound event {event_name!r} 'sounds' field must be an array.")
                        continue
                    for index, entry in enumerate(sounds):
                        if isinstance(entry, str):
                            sound_name, sound_type = entry, "file"
                        elif isinstance(entry, dict):
                            sound_name = entry.get("name")
                            sound_type = entry.get("type", "file")
                            if not isinstance(sound_name, str):
                                issue("error", path, "Sound entry objects require a string 'name'.",
                                      f"$.{event_name}.sounds[{index}].name")
                                continue
                            if sound_type not in ("file", "event"):
                                issue("error", path, "Sound entry 'type' must be 'file' or 'event'.",
                                      f"$.{event_name}.sounds[{index}].type")
                                continue
                            for field_name in ("volume", "pitch"):
                                if field_name in entry and (
                                    isinstance(entry[field_name], bool)
                                    or not isinstance(entry[field_name], (int, float))
                                    or entry[field_name] <= 0
                                ):
                                    issue("error", path, f"Sound entry '{field_name}' must be a positive number.",
                                          f"$.{event_name}.sounds[{index}].{field_name}")
                            if "weight" in entry and (
                                not isinstance(entry["weight"], int) or isinstance(entry["weight"], bool)
                                or not 1 <= entry["weight"] <= 2_147_483_647
                            ):
                                issue("error", path, "Sound entry 'weight' must be a positive 32-bit integer.",
                                      f"$.{event_name}.sounds[{index}].weight")
                            for field_name in ("stream", "preload"):
                                if field_name in entry and not isinstance(entry[field_name], bool):
                                    issue("error", path, f"Sound entry '{field_name}' must be a boolean.",
                                          f"$.{event_name}.sounds[{index}].{field_name}")
                            if "attenuation_distance" in entry and (
                                not isinstance(entry["attenuation_distance"], int)
                                or isinstance(entry["attenuation_distance"], bool)
                                or not 1 <= entry["attenuation_distance"] <= 2_147_483_647
                            ):
                                issue("error", path, "Sound entry 'attenuation_distance' must be a positive 32-bit integer.",
                                      f"$.{event_name}.sounds[{index}].attenuation_distance")
                        else:
                            issue("error", path, "Sound entries must be strings or objects.",
                                  f"$.{event_name}.sounds[{index}]")
                            continue
                        reference = sound_name if ":" in sound_name else f"{sound_namespace}:{sound_name}"
                        parsed = _resource_location(reference)
                        if parsed is None:
                            issue("error", path, f"Invalid sound resource location: {sound_name!r}.",
                                  f"$.{event_name}.sounds[{index}]")
                            continue
                        if sound_type == "event":
                            continue
                        namespace, sound_path = parsed
                        if namespace not in known_namespaces:
                            continue
                        filename = sound_path if sound_path.endswith(".ogg") else f"{sound_path}.ogg"
                        target = resource_dir / namespace / "sounds" / filename
                        if not target.is_file():
                            issue("warning", path,
                                  f"Referenced sound file is not present in this pack: {reference!r}.",
                                  f"$.{event_name}.sounds[{index}]")

    return ValidationResult(directory, selected_type, tuple(issues))
