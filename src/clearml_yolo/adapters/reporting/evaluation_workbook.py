"""Write per-split evaluation and candidate-only workbooks from computed values.

Workbooks are rendered from an already evaluated split; nothing here matches boxes or
calibrates thresholds. The metric sheets come first, then the ``Dataset counts`` sheet, and
only then the identity annotation: annotation fingerprints the finished package, so any later
cell edit would make the workbook fail ingestion. A workbook without a model identity
receives only the readable-alias envelope. Row-level evidence (ground-truth and prediction
matches, thresholds, methodology) is written as sibling CSV files rather than sheets so large
tables and arbitrary text survive exactly; floats use 17 significant digits. The four
confidence-interval plots, both dashboards and the confusion matrix must already exist; a
missing file or a different plot inventory fails the split.
"""

from pathlib import Path
from typing import Any, cast

import pandas as pd
from report_generator.v2 import write_candidate_workbook as write_candidate
from report_generator.v2 import write_evaluation_workbook as write_evaluation

from clearml_yolo.adapters.observability.tracing import trace_operation
from clearml_yolo.adapters.reporting.evaluation import summarize_evaluation as summarize_metrics
from clearml_yolo.adapters.reporting.population_counts import population_evidence
from clearml_yolo.adapters.reporting.workbook_identity import (
    annotate_workbook,
    humanize_workbook,
    read_dashboard,
)
from clearml_yolo.adapters.storage.filesystem import write_path
from clearml_yolo.core.evaluation.models import EvaluatedSplit
from clearml_yolo.core.identity import IdentityLinks


@trace_operation("report.candidate.workbook")
def write_candidate_workbook(path: Path, per_class: pd.DataFrame, summary: dict[str, float]) -> None:
    """Retain candidate diagnostics when no automatic baseline is available."""
    path = write_path(path)
    write_candidate(path, per_class, summary)
    humanize_workbook(path)


def _confusion_table(path: Path) -> pd.DataFrame:
    # Decode original cells before pandas can infer numeric or missing axis labels.
    raw = read_dashboard(path, header=None, dtype=object, keep_default_na=False)
    return pd.DataFrame(
        raw.iloc[1:, 1:].to_numpy().tolist(),
        index=pd.Index(raw.iloc[1:, 0].tolist(), name=raw.iloc[0, 0] or None),
        columns=raw.iloc[0, 1:].tolist(),
    )


@trace_operation("report.evaluation.workbook")
def write_evaluation_workbook(
    path: Path,
    evaluated: EvaluatedSplit,
    *,
    methodology: dict[str, Any],
    links: IdentityLinks | None = None,
) -> dict[str, Path]:
    """Write metric tables to Excel and row-level evidence/metadata to CSV."""
    path = write_path(path)
    required_diagnostics = [
        evaluated.dashboard_path,
        evaluated.dtrk_dashboard_path,
        evaluated.confusion_matrix_path,
        *evaluated.plot_paths.values(),
    ]
    missing = [str(item) for item in required_diagnostics if not item.is_file()]
    if missing:
        raise FileNotFoundError(f"Required local evaluation diagnostics are missing: {missing}")
    expected_plots = {"recall", "precision", "perebrak", "nedobrak"}
    if set(evaluated.plot_paths) != expected_plots:
        raise ValueError(
            f"Evaluation plot inventory mismatch: expected={sorted(expected_plots)}, "
            f"actual={sorted(evaluated.plot_paths)}"
        )
    sidecars = {
        write_path(path.with_name(f"{path.stem}_ground_truth_matches.csv")): evaluated.gt_matches,
        write_path(path.with_name(f"{path.stem}_prediction_matches.csv")): evaluated.pred_matches,
        write_path(path.with_name(f"{path.stem}_thresholds.csv")): pd.DataFrame(
            sorted(evaluated.thresholds.items()), columns=["class_name", "confidence"]
        ),
    }
    methodology_path = write_path(path.with_name(f"{path.stem}_methodology.csv"))
    # Diagnostics are existing files. samefile covers literal, symlink and hard-link aliases.
    for output in (path, *sidecars, methodology_path):
        if output.exists() and any(output.samefile(diagnostic) for diagnostic in required_diagnostics):
            raise ValueError(f"Evaluation output must not alias a required diagnostic: {output}")
    per_class, summary = summarize_metrics(evaluated.metrics)
    confusion = _confusion_table(evaluated.confusion_matrix_path)
    tables = write_evaluation(
        path,
        pd.DataFrame([summary]),
        per_class.rename_axis("class_name").reset_index(),
        confusion,
        sidecars=sidecars,
        methodology=methodology,
        methodology_path=methodology_path,
        populations={"model": population_evidence(evaluated.model_identity, evaluated.population_counts)},
    )
    if evaluated.model_identity is not None:
        annotate_workbook(path, {"model": evaluated.model_identity}, links=None if links is None else {"model": links})
    else:
        humanize_workbook(path)
    return cast(dict[str, Path], tables)
