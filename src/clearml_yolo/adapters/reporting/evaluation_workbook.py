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

import json
from pathlib import Path
from typing import Any

import pandas as pd
from report_generator.v2 import write_literal_table

from clearml_yolo.adapters.observability.tracing import trace_operation
from clearml_yolo.adapters.reporting.evaluation import summarize_evaluation as summarize_metrics
from clearml_yolo.adapters.reporting.population_counts import annotate_population_counts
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
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        write_literal_table(writer, "Classes", per_class, index=True)
        write_literal_table(writer, "Summary", pd.DataFrame([summary]), index=False)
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
    for title in ("ground_truth_matches", "prediction_matches", "thresholds", "methodology"):
        write_path(path.with_name(f"{path.stem}_{title}.csv"))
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
    per_class, summary = summarize_metrics(evaluated.metrics)
    confusion = _confusion_table(evaluated.confusion_matrix_path)
    thresholds = pd.DataFrame(sorted(evaluated.thresholds.items()), columns=["class_name", "confidence"])
    summary_frame = pd.DataFrame([summary])
    per_class_frame = per_class.rename_axis("class_name").reset_index()
    path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        write_literal_table(writer, "summary", summary_frame, index=False)
        write_literal_table(writer, "per_class", per_class_frame, index=False)
        write_literal_table(writer, "confusion_matrix", confusion, index=True)
    annotate_population_counts(path, {"model": (evaluated.model_identity, evaluated.population_counts)})
    if evaluated.model_identity is not None:
        annotate_workbook(path, {"model": evaluated.model_identity}, links=None if links is None else {"model": links})
    else:
        humanize_workbook(path)
    tables: dict[str, Path] = {}
    for title, frame in {
        "ground_truth_matches": evaluated.gt_matches,
        "prediction_matches": evaluated.pred_matches,
        "thresholds": thresholds,
        "methodology": _methodology_frame(methodology),
    }.items():
        table_path = write_path(path.with_name(f"{path.stem}_{title}.csv"))
        frame.to_csv(table_path, index=False, float_format="%.17g")
        tables[table_path.stem] = table_path
    return tables


def _methodology_frame(values: dict[str, Any]) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "parameter": list(values),
            "value": [json.dumps(value, ensure_ascii=False, sort_keys=True) for value in values.values()],
        }
    )
