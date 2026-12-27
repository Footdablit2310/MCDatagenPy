# Blockstate variants

MCDatagenPy supports **manual, variants-only blockstate generation** for its
Minecraft Java Edition 1.21.1 target. It writes the variant keys and model
applications supplied by the caller. It does not inspect block properties,
discover valid states, expand combinations, or generate multipart definitions.

## Public API

The blockstate API is available from the package root:

```python
from mc_datagen_py import BlockState, BlockStateVariant
```

It is also exposed through `ClientAssetProvider.blockstate(identifier, data)`.

### `BlockStateVariant`

```python
BlockStateVariant(
    model: str,
    x: int = 0,
    y: int = 0,
    uvlock: bool = False,
    weight: int = 1,
)
```

Represents one model application:

| Argument | Meaning | Validation / default |
|---|---|---|
| `model` | Model resource location, such as `example:block/machine` | Must be a non-empty string |
| `x` | X-axis model rotation | One of `0`, `90`, `180`, `270`; default `0` |
| `y` | Y-axis model rotation | One of `0`, `90`, `180`, `270`; default `0` |
| `uvlock` | Whether UV orientation is locked during rotation | Boolean; default `False` |
| `weight` | Relative selection weight when alternatives are present | Positive integer; default `1` |

Boolean values are not accepted as rotations or weights, even though Python
treats `bool` as a subclass of `int`. The builder omits default-valued
optional fields from its JSON representation. For example, a default
application serializes to:

```json
{"model": "example:block/machine"}
```

An application with all options set may serialize as:

```json
{
  "model": "example:block/machine_rotated",
  "x": 90,
  "y": 180,
  "uvlock": true,
  "weight": 3
}
```

The builder checks that `model` is a non-empty string; it does not resolve
the model file or prove that Minecraft can load it. Use the pack validator
for its supported local-reference checks and Minecraft for runtime verification.

### `BlockState`

```python
BlockState(
    variants: Mapping[
        str,
        BlockStateVariant
        | Mapping[str, Any]
        | Sequence[BlockStateVariant | Mapping[str, Any]]
    ]
)
```

The mapping must be non-empty and every key must be a string. Keys are
preserved verbatim: MCDatagenPy does not parse property names or normalize
their ordering.

Common key forms include:

- `""`: the default variant for a block without listed property assignments.
- `"facing=north"`: one explicit property assignment.
- `"facing=north,lit=true"`: multiple comma-separated assignments.

The caller is responsible for ensuring that each key matches the block's
actual state properties and that every required state is represented.

Each mapping value can be:

1. A single `BlockStateVariant`.
2. A raw mapping describing one model application.
3. A non-empty sequence containing `BlockStateVariant` objects and/or raw
   application mappings. A sequence represents weighted alternatives.

An empty sequence is rejected. Sequences containing strings or other
non-mapping, non-`BlockStateVariant` values are rejected. Raw mappings are
intentionally an escape hatch: their inner fields are copied as supplied and
are not schema-validated by `BlockState`.

## Example: explicit facing variants

```python
from mc_datagen_py import (
    DatagenProject,
    VanillaDatagen,
    BlockState,
    BlockStateVariant,
)

project = DatagenProject("build/generated", namespace="example")
datagen = VanillaDatagen(project)

state = BlockState({
    "facing=north": BlockStateVariant("example:block/machine", y=0),
    "facing=east": BlockStateVariant("example:block/machine", y=90),
    "facing=south": BlockStateVariant("example:block/machine", y=180),
    "facing=west": BlockStateVariant("example:block/machine", y=270),
})

resource = datagen.client.blockstate("example:machine", state)
project.generate()
```

The generated file is:

```text
assets/example/blockstates/machine.json
```

Its JSON contains only the supplied `variants` object.

## Example: weighted alternatives

A variant value can be a sequence of applications. The `weight` field
controls the relative weight of each alternative in Minecraft's variant
selection:

```python
state = BlockState({
    "": (
        BlockStateVariant("example:block/machine_a", weight=3),
        BlockStateVariant("example:block/machine_b", weight=1),
    ),
})
```

This emits a JSON array under the empty variant key. The weights are not
normalized; the values are written as supplied.

## Raw JSON mappings

The provider also accepts a raw mapping:

```python
datagen.client.blockstate(
    "example:machine",
    {
        "variants": {
            "": {"model": "minecraft:block/cube_all"},
            "powered=true": {
                "model": "example:block/machine_powered",
                "y": 90,
            },
        },
    },
)
```

The raw document must contain a non-empty `variants` mapping. A top-level
`multipart` key is rejected. Raw model application objects are passed through
without full field-level validation, so use `BlockStateVariant` when its
validated fields are sufficient.

## Output path and identifiers

The identifier's namespace determines the `assets/<namespace>` directory,
and its path determines the blockstate filename:

- `example:machine` → `assets/example/blockstates/machine.json`
- `example:machines/advanced` → `assets/example/blockstates/machines/advanced.json`

If the identifier path begins with `block/`, that prefix is removed before
the blockstate directory is added. For example, `example:block/machine`
also targets `assets/example/blockstates/machine.json`.

A plain string identifier without an explicit namespace uses the project's
default namespace, following the normal identifier rules.

## Deliberate boundaries

- **Variants only:** multipart output and multipart condition builders are not
  supported.
- **Manual state coverage:** no blockstate inference, property discovery,
  Cartesian-product expansion, or automatic default variants.
- **No model generation side effect:** blockstate generation does not create
  the referenced block models.
- **No runtime codec:** this API performs basic Python-side shape checks; it
  does not invoke Mojang's blockstate codec or launch Minecraft.
- **Version target:** rotation constraints and documented behavior target
  Minecraft Java Edition 1.21.1.

See the [API reference](api.md), [compatibility boundaries](compatibility.md),
and [format audit](wiki-audit.md) for the broader package contract.
