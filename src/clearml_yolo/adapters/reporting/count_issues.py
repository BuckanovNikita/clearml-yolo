"""Present checkpoint-owned training counts through the released reporting API."""

from collections.abc import Mapping
from pathlib import Path

import pandas as pd
from report_generator.v2 import CountPartition, partition_counts
from report_generator.v2 import apply_training_counts as write_training_counts
from report_generator.v2.counts import ISSUES_SHEET, TRAIN_COLUMN, UNKNOWN_SHEET

from clearml_yolo.adapters.reporting.workbook_identity import METADATA_LAYERS
from clearml_yolo.adapters.storage.filesystem import write_path

__all__ = [
    "ISSUES_SHEET",
    "TRAIN_COLUMN",
    "UNKNOWN_SHEET",
    "CountPartition",
    "apply_training_counts",
    "partition_counts",
]


def apply_training_counts(frame: pd.DataFrame, path: Path, counts: Mapping[str, int] | None) -> None:
    """Publish the dashboard and update its frame with the same training evidence."""
    write_training_counts(frame, write_path(path), counts, layers=METADATA_LAYERS)
