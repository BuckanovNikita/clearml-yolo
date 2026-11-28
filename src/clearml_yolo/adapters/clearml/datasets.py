"""Resolve finalized annotation datasets and retain the downloaded CSV provenance."""

import hashlib
from pathlib import Path

from detection_dataset_contract import classify_inventory, validate_bundle_version
from ruamel.yaml import YAML
from ruamel.yaml.error import YAMLError

from clearml_yolo.adapters.observability.tracing import trace_operation
from clearml_yolo.application.contracts import ClearMLDatasetRef, ResolvedGroundTruth


class ClearMLGroundTruthRepository:
    def resolve(self, reference: ClearMLDatasetRef) -> ResolvedGroundTruth:
        """Use SDK caching for root dataset.csv and retain exact source provenance."""
        from clearml import Dataset

        selector = (
            {"dataset_id": reference.dataset_id}
            if reference.dataset_id is not None
            else {"dataset_project": reference.project_name, "dataset_name": reference.name}
        )
        if reference.version is not None:
            selector["dataset_version"] = reference.version
        with trace_operation("clearml.dataset.resolve", context=selector):
            dataset = Dataset.get(**selector, only_completed=True, auto_create=False)
            if not dataset.is_final():
                raise ValueError("Ground-truth ClearML dataset must be finalized")
            files = dataset.list_files()
            if "dataset.csv" not in files:
                raise FileNotFoundError("Ground-truth ClearML dataset requires root dataset.csv")
            inventory = classify_inventory(files)
            selected = ["dataset.csv"] if inventory == "csv" else ["dataset.csv", "dataset.yaml"]
            directory = dataset.get_local_copy(files=selected, raise_on_error=True, use_soft_links=False)
            if inventory != "csv":
                metadata_path = Path(directory) / "dataset.yaml"
                try:
                    metadata = YAML(typ="safe").load(metadata_path)
                except (UnicodeError, YAMLError) as error:
                    raise ValueError(f"Invalid bundle metadata in {metadata_path}: {error}") from error
                validate_bundle_version(metadata)
            path = Path(directory) / "dataset.csv"
            if not path.is_file():
                raise FileNotFoundError(f"Downloaded ClearML dataset has no dataset.csv: {path}")
            with path.open("rb") as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            return ResolvedGroundTruth(
                path=path,
                dataset_id=dataset.id,
                project_name=dataset.project,
                name=dataset.name,
                version=dataset.version,
                csv_sha256=digest,
            )
