"""Optional SNBT and binary NBT conversion helpers.

Install the optional dependency with pip install mc-datagen-py[nbt].
"""
from __future__ import annotations
import gzip
from io import BytesIO
from pathlib import Path
from typing import Any

def _nbtlib() -> Any:
    try:
        import nbtlib
    except ImportError as exc:
        raise ImportError("SNBT/NBT support requires the optional 'nbt' extra; install it with 'pip install mc-datagen-py[nbt]'.") from exc
    return nbtlib

def parse_snbt(text: str) -> Any:
    """Parse SNBT and require a compound root tag."""
    if not isinstance(text, str):
        raise TypeError("SNBT input must be text.")
    nbtlib = _nbtlib()
    tag = nbtlib.parse_nbt(text)
    if not isinstance(tag, nbtlib.tag.Compound):
        raise ValueError("An NBT file must have a compound root tag.")
    return tag

def serialize_snbt(tag: Any, *, compact: bool = False) -> str:
    """Serialize an NBT tag to SNBT."""
    nbtlib = _nbtlib()
    if not isinstance(tag, nbtlib.tag.Base):
        raise TypeError("tag must be an nbtlib NBT tag.")
    return nbtlib.serialize_tag(tag, compact=compact)

def read_nbt(path: str | Path, *, byteorder: str = "big") -> Any:
    """Read an NBT file, detecting gzip compression automatically."""
    if byteorder not in {"big", "little"}:
        raise ValueError("byteorder must be 'big' or 'little'.")
    return _nbtlib().load(Path(path), byteorder=byteorder)

def nbt_bytes(snbt: str, *, root_name: str = "", gzipped: bool = True, byteorder: str = "big") -> bytes:
    """Encode compound-root SNBT as binary NBT bytes."""
    if byteorder not in {"big", "little"}:
        raise ValueError("byteorder must be 'big' or 'little'.")
    nbtlib = _nbtlib()
    tag = parse_snbt(snbt)
    file = nbtlib.File(tag, gzipped=False, byteorder=byteorder)
    file.root_name = root_name
    buffer = BytesIO()
    file.write(buffer, byteorder)
    payload = buffer.getvalue()
    return gzip.compress(payload) if gzipped else payload

def write_nbt(path: str | Path, snbt: str, *, root_name: str = "", gzipped: bool = True, byteorder: str = "big") -> Path:
    """Convert SNBT text to an NBT file and return its path."""
    destination = Path(path)
    if destination.suffix != ".nbt":
        raise ValueError("Binary NBT output files must use the .nbt extension.")
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(nbt_bytes(snbt, root_name=root_name, gzipped=gzipped, byteorder=byteorder))
    return destination

def convert_nbt_to_snbt(source: str | Path, destination: str | Path, *, compact: bool = False, byteorder: str = "big") -> Path:
    """Convert a binary NBT file to an SNBT text file."""
    target = Path(destination)
    if target.suffix != ".snbt":
        raise ValueError("SNBT output files must use the .snbt extension.")
    nbt_file = read_nbt(source, byteorder=byteorder)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(serialize_snbt(nbt_file, compact=compact) + "\n", encoding="utf-8")
    return target

def convert_snbt_to_nbt(source: str | Path, destination: str | Path, *, root_name: str = "", gzipped: bool = True, byteorder: str = "big") -> Path:
    """Convert an SNBT text file to binary NBT."""
    source_path = Path(source)
    if source_path.suffix != ".snbt":
        raise ValueError("SNBT input files must use the .snbt extension.")
    return write_nbt(destination, source_path.read_text(encoding="utf-8"), root_name=root_name, gzipped=gzipped, byteorder=byteorder)
