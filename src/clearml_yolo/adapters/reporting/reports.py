"""Build paired developer and business report workbooks with report-generator.

Inputs are two per-model dashboards (candidate and baseline), read through
``deannotated_workbook`` so identity and alias envelopes are validated and the original
metric layout is recovered before any value is read. A statistical comparison workbook is
not a valid input. Rows whose training count is missing or invalid are partitioned out
before the builders run, because the builders treat the training-count column as an
eligibility filter; those rows are kept for the ``Unknown training count`` and
``Report issues`` sheets appended afterwards. The developer builder presents availability
counts below each table. The business builder writes its one fixed-column layout, which
shows no availability counts. Reporting never chooses a statistical protocol or
recalculates values. The file workflow annotates the finished outputs in its caller. Structured
inputs supply both identities directly to this adapter.
"""

from pathlib import Path
from typing import Protocol

import pandas as pd
from loguru import logger

from clearml_yolo.adapters.observability.tracing import trace_operation
from clearml_yolo.adapters.reporting.count_issues import annotate_count_issues, partition_counts
from clearml_yolo.adapters.reporting.workbook_identity import (
    annotate_workbook,
    deannotated_workbook,
)
from clearml_yolo.adapters.storage.filesystem import write_path
from clearml_yolo.application.contracts import PairedDashboards, ReportDashboard
from clearml_yolo.core.identity import ModelIdentity
from clearml_yolo.core.report_counts import TrainingCountIssue


@trace_operation("report.build")
def build_reports(
    candidate: Path,
    baseline: Path,
    dev_path: Path,
    business_path: Path,
    config_path: str | Path | None,
) -> tuple[TrainingCountIssue, ...]:
    from report_generator.v2 import read_metrics_table

    dev_path = write_path(dev_path)
    business_path = write_path(business_path)
    with (
        deannotated_workbook(candidate) as candidate_source,
        deannotated_workbook(baseline) as baseline_source,
        trace_operation("report.workbooks.read"),
    ):
        return _render_tables(
            read_metrics_table(candidate_source),
            read_metrics_table(baseline_source),
            dev_path,
            business_path,
            config_path,
        )


class ReportTable(Protocol):
    """A per-model report-generator metrics table."""

    @property
    def frame(self) -> pd.DataFrame: ...

    @property
    def source_name(self) -> str: ...

    @property
    def source_path(self) -> Path | None: ...


def build_reports_from_tables(
    candidate: ReportTable,
    baseline: ReportTable,
    dev_path: Path,
    business_path: Path,
    config_path: str | Path | None = None,
    *,
    candidate_identity: ModelIdentity,
    baseline_identity: ModelIdentity,
) -> tuple[TrainingCountIssue, ...]:
    """Render complete per-model tables and annotate both results with their identities."""
    issues = _render_tables(candidate, baseline, dev_path, business_path, config_path)
    identities = {"candidate": candidate_identity, "baseline": baseline_identity}
    for path in (dev_path, business_path):
        annotate_workbook(path, identities)
    return issues


def _dashboard_table(dashboard: ReportDashboard) -> ReportTable:
    from report_generator.v2 import MetricsTable

    labels = dashboard.frame.index
    classes = [isinstance(label, str) and bool(label.strip()) and label != "Среднее" for label in labels]
    frame = dashboard.frame.loc[classes].rename_axis("Класс").reset_index()
    table: ReportTable = MetricsTable(frame, dashboard.path.name, dashboard.path)
    return table


def render_dashboards(
    dashboards: PairedDashboards, dev_path: Path, business_path: Path, config_path: str | Path | None
) -> tuple[TrainingCountIssue, ...]:
    return _render_tables(
        _dashboard_table(dashboards.candidate),
        _dashboard_table(dashboards.baseline),
        dev_path,
        business_path,
        config_path,
    )


def _render_tables(
    candidate: ReportTable,
    baseline: ReportTable,
    dev_path: Path,
    business_path: Path,
    config_path: str | Path | None,
) -> tuple[TrainingCountIssue, ...]:
    from report_generator.config import Config
    from report_generator.v2 import BusinessReportBuilder, DevReportBuilder, PresentationOptions

    dev_path = write_path(dev_path)
    business_path = write_path(business_path)
    for role, table in (("candidate", candidate), ("baseline", baseline)):
        if not {"ap50", "f1_score"}.intersection(table.frame.columns):
            raise ValueError(
                f"The {role} input is not a per-model metrics dashboard: "
                f"{table.source_name}. Use the candidate and baseline dashboards, "
                "not the statistical comparison workbook."
            )
    partitions = (partition_counts(candidate, "candidate"), partition_counts(baseline, "baseline"))
    candidate_reader, baseline_reader = (partition.table for partition in partitions)
    with trace_operation("report.config.load"):
        config = Config.load(config_path) if config_path else Config.load()
    with trace_operation("report.developer.build", context={"path": str(dev_path)}):
        DevReportBuilder(
            candidate_reader, baseline_reader, config, presentation=PresentationOptions(counts="below_table")
        ).build(dev_path)
    with trace_operation("report.business.build", context={"path": str(business_path)}):
        BusinessReportBuilder(candidate_reader, baseline_reader, config).build(business_path)
    issues = tuple(issue for partition in partitions for issue in partition.issues)
    for path in (dev_path, business_path):
        annotate_count_issues(path, partitions)
    if issues:
        logger.warning(
            "Reports contain {} unavailable training counts; affected classes are excluded "
            "from training-count-filtered aggregates. See Report issues worksheets.",
            len(issues),
        )
    return issues
