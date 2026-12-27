# CLI reference

The installed command is `mc-datagen-py`. It operates on existing pack directories; resource generation itself is performed through the Python API.

## Version

```bash
mc-datagen-py --version
mc-datagen-py --minecraft-version
```

## Validate

```bash
mc-datagen-py validate SOURCE [--type auto|datapack|resourcepack] [--strict] [--format text|json]
```

Options:

- `SOURCE`: directory containing the pack.
- `--type`: explicit pack type. Auto-detection uses `data/` or `assets/`; when both are present, specify the type.
- `--strict`: warnings cause a nonzero exit status.
- `--format`: human-readable text or machine-readable JSON.

Exit statuses:

| Status | Meaning |
|---:|---|
| `0` | Validation succeeded under the selected strictness |
| `1` | Validation errors, or warnings in strict mode |
| `2` | Invalid arguments, unreadable paths, or another command error |

## Package

```bash
mc-datagen-py package SOURCE [--type auto|datapack|resourcepack] [--output ZIP] [--strict] [--no-validate] [--overwrite]
```

Packaging validates by default and creates a ZIP with pack files at the archive root. The output archive must be outside the source directory. Existing archives are preserved unless `--overwrite` is passed.

- `--output` / `-o`: destination ZIP path. Defaults to a sibling archive named after the source directory.
- `--no-validate`: skip the validation pass.
- `--strict`: treat validation warnings as failures.
- `--overwrite`: replace an existing archive.

The command does not mutate or generate files inside the source pack.
