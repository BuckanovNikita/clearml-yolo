"""Present checkpoint-owned training counts through the released reporting API."""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol, cast

import pandas as pd
from report_generator.v2 import CountPartition as SharedPartition
from report_generator.v2 import MetricsTable
from report_generator.v2 import TrainingCountIssue as SharedIssue
from report_generator.v2 import apply_training_counts as write_training_counts
from report_generator.v2 import partition_counts as partition_table
from report_generator.v2.counts import ISSUES_SHEET, TRAIN_COLUMN, UNKNOWN_SHEET

from clearml_yolo.adapters.reporting.workbook_identity import METADATA_LAYERS
from clearml_yolo.adapters.storage.filesystem import write_path
from clearml_yolo.core.report_counts import TrainingCountIssue, training_count

__all__ = [
    "ISSUES_SHEET",
    "TRAIN_COLUMN",
    "UNKNOWN_SHEET",
    "CountPartition",
    "TrainingCountIssue",
    "annotate_count_issues",
    "apply_training_counts",
    "partition_counts",
    "training_count",
]


def apply_training_counts(frame: pd.DataFrame, path: Path, counts: Mapping[str, int] | None) -> None:
    """Publish the dashboard and update its frame with the same training evidence."""
    write_training_counts(frame, write_path(path), counts, layers=METADATA_LAYERS)


class ReportTable(Protocol):
    """A per-model report-generator metrics table."""

    @property
    def frame(self) -> pd.DataFrame: ...

    @property
    def source_name(self) -> str: ...

    @property
    def source_path(self) -> Path | None: ...


@dataclass(frozen=True)
class CountPartition:
    """Historical CY result for count eligibility and visible issue evidence."""

    table: MetricsTable
    unknown: pd.DataFrame
    issues: tuple[TrainingCountIssue, ...]


def training_count_issues(issues: Iterable[SharedIssue]) -> tuple[TrainingCountIssue, ...]:
    return tuple(
        TrainingCountIssue(issue.model, str(issue.class_name), str(issue.field), issue.reason) for issue in issues
    )


def partition_counts(table: ReportTable, model: str) -> CountPartition:
    # Historical callers may pass duck-typed tables with raw labels that MetricsTable would reject.
    # partition_counts reads only ``frame`` and returns a validated MetricsTable for eligible rows.
    partition = partition_table(cast(MetricsTable, table), model)
    return CountPartition(partition.table, partition.unknown, training_count_issues(partition.issues))


def annotate_count_issues(path: Path, partitions: tuple[CountPartition, ...]) -> None:
    """Append diagnostics from the caller's partitions to the existing workbook."""
    if not any(partition.issues for partition in partitions):
        return
    from report_generator.v2 import annotate_count_issues as annotate

    shared = [
        SharedPartition(
            partition.table,
            partition.unknown,
            tuple(SharedIssue(issue.model, issue.class_name, issue.field, issue.reason) for issue in partition.issues),
        )
        for partition in partitions
    ]
    annotate(write_path(path), shared, layers=METADATA_LAYERS)
