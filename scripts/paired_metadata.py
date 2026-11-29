"""Verify that the installed wheel owns both Python packages and every console script."""

import sys
import tomllib
from importlib.metadata import distribution
from pathlib import Path

import clearml_yolo
import cy_queue


def main() -> None:
    project = tomllib.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["project"]
    installed = distribution("clearml-yolo")
    if installed.version != project["version"]:
        raise ValueError("Installed wheel version differs from the source project")
    scripts = {entry.name: entry.value for entry in installed.entry_points if entry.group == "console_scripts"}
    if scripts != project["scripts"]:
        raise ValueError(f"Installed command list differs from source: {scripts}")
    owned = {Path(str(installed.locate_file(file))).resolve() for file in installed.files or ()}
    for module in (clearml_yolo, cy_queue):
        if module.__file__ is None or Path(module.__file__).resolve() not in owned:
            raise ValueError(f"Installed wheel does not own {module.__name__}")
    for name in scripts:
        if (Path(sys.executable).parent / name).resolve() not in owned:
            raise ValueError(f"Installed wheel does not own the {name} command")


if __name__ == "__main__":
    main()
