"""Portable export provenance and TensorRT optimization profiles."""

from pathlib import Path

from clearml_yolo.adapters.storage.filesystem import file_sha256, write_path
from clearml_yolo.core.export import ExportMetadata

sha256 = file_sha256


def write_metadata(metadata: ExportMetadata, destination: Path) -> None:
    destination = write_path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(metadata.model_dump_json(indent=2) + "\n", encoding="utf-8")


def read_metadata(path: Path) -> ExportMetadata:
    return ExportMetadata.model_validate_json(path.read_text(encoding="utf-8"))
