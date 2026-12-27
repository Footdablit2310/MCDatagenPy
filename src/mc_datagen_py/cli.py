"""Command-line entry point."""

from __future__ import annotations

import argparse

from ._version import MINECRAFT_VERSION, PROJECT_VERSION, __version__


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="mc-datagen-py",
        description="Pythonic Minecraft datapack and resource-pack generation.",
    )
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument(
        "--minecraft-version",
        action="version",
        version=f"Minecraft {MINECRAFT_VERSION} / MCDatagenPy {PROJECT_VERSION}",
    )
    parser.parse_args()


if __name__ == "__main__":
    main()
