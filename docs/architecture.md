# Architecture

MCDatagenPy is a Python-native file generator. It separates resource construction, registration, and filesystem output.

## Resource lifecycle

1. A caller constructs a project or high-level pack facade.
2. A provider converts a typed builder or raw mapping into a resource object.
3. The project registers that resource under a relative pack path.
4. `validate()` preflights paths and JSON serialization.
5. `generate()` writes registered resources.

The project rejects duplicate target paths so accidental overwrites are detected before generation.

## Layers

- **Identifiers:** normalize Minecraft resource locations.
- **Resources:** represent JSON, text, and binary files.
- **Projects:** collect resources and write them to a pack root.
- **Providers:** map domain operations to conventional Minecraft paths.
- **Typed builders:** provide ergonomic constructors and limited structural validation.
- **Validation:** inspect an existing pack statically.
- **Packaging:** create ZIP archives from an existing pack directory.
- **CLI:** expose validation and packaging to build scripts.

## Design boundaries

Typed builders intentionally model common outer structures rather than reproducing every versioned Minecraft codec. For less common fields, callers can supply JSON-compatible mappings. This keeps the library useful for modded content without maintaining a second implementation of the game's entire codec system.

Validation is separate from generation and is conservative about references to external namespaces. A reference missing from the current pack may be supplied by Minecraft or another mod/resource pack.

The package does not launch a game, introspect runtime registries, or provide Java-side registration.
