"""Command-line interface for validation and pack packaging."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Sequence

from ._version import MINECRAFT_VERSION, PROJECT_VERSION, __version__
from .packaging import PackValidationError, package_pack
from .validation import PackType, ValidationResult, infer_pack_type, validate_pack


def _add_type_argument(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--type",
        choices=("auto", "datapack", "resourcepack"),
        default="auto",
        help="Pack type. Auto-detects from data/ or assets/ when unambiguous.",
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="mc-datagen-py",
        description="Generate, validate, and package Minecraft datapacks and resource packs.",
    )
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument(
        "--minecraft-version",
        action="version",
        version=f"Minecraft {MINECRAFT_VERSION} / MCDatagenPy {PROJECT_VERSION}",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    validate_parser = commands.add_parser(
        "validate", help="Validate an existing datapack or resource-pack directory."
    )
    validate_parser.add_argument("source", type=Path, help="Pack directory to validate.")
    _add_type_argument(validate_parser)
    validate_parser.add_argument("--minecraft-version", choices=(MINECRAFT_VERSION,),
                                 default=MINECRAFT_VERSION,
                                 help="Minecraft version targeted by this package.")
    validate_parser.add_argument("--strict", action="store_true",
                                 help="Treat warnings as failures.")
    validate_parser.add_argument("--format", choices=("text", "json"), default="text",
                                 help="Validation report format.")

    package_parser = commands.add_parser(
        "package", help="Package an existing pack directory into a ZIP archive."
    )
    package_parser.add_argument("source", type=Path, help="Pack directory to package.")
    _add_type_argument(package_parser)
    package_parser.add_argument("--minecraft-version", choices=(MINECRAFT_VERSION,),
                                 default=MINECRAFT_VERSION,
                                 help="Minecraft version targeted by this package.")
    package_parser.add_argument("--output", "-o", type=Path,
                                help="Output ZIP path (default: <source-name>.zip beside the source).")
    package_parser.add_argument("--strict", action="store_true",
                                help="Treat validation warnings as failures.")
    package_parser.add_argument("--no-validate", action="store_true",
                                help="Skip validation before packaging.")
    package_parser.add_argument("--overwrite", action="store_true",
                                help="Replace an existing output archive.")
    return parser


def _resolve_type(source: Path, requested: str) -> PackType:
    if requested == "auto":
        return infer_pack_type(source)
    return requested  # type: ignore[return-value]


def _print_result(result: ValidationResult, *, output_format: str,
                  strict: bool = False) -> None:
    if output_format == "json":
        payload = result.to_dict()
        if strict and result.warnings:
            payload["ok"] = False
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return
    for issue in result.issues:
        location = issue.path
        if issue.json_path:
            location += f":{issue.json_path}"
        print(f"{issue.severity.upper()}: {location}: {issue.message}")
    if result.succeeds(strict=strict):
        print(f"Valid {result.pack_type}: {len(result.warnings)} warning(s).")
    elif result.ok:
        print(f"Failed strict validation: {len(result.warnings)} warning(s).")
    else:
        print(f"Invalid {result.pack_type}: {len(result.errors)} error(s), "
              f"{len(result.warnings)} warning(s).")


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        pack_type = _resolve_type(args.source, args.type)
        if args.command == "validate":
            result = validate_pack(args.source, pack_type=pack_type)
            _print_result(result, output_format=args.format, strict=args.strict)
            return 0 if result.succeeds(strict=args.strict) else 1

        if args.command == "package":
            destination = args.output or args.source.parent / f"{args.source.name}.zip"
            archive = package_pack(
                args.source,
                destination,
                pack_type=pack_type,
                validate=not args.no_validate,
                strict=args.strict,
                overwrite=args.overwrite,
            )
            print(f"Packaged {pack_type}: {archive}")
            return 0
    except PackValidationError as exc:
        _print_result(exc.result, output_format="text", strict=exc.strict)
        return 1
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    parser.error("Unknown command.")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
