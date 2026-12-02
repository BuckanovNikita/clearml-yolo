"""Publish readable current-model plots and comparison headline values to ClearML.

Detailed comparisons remain downloadable reports. Every entry point is a no-op for
workers (task=None); rendering never recomputes evaluation observations.
"""

from collections.abc import Mapping, Sequence
from html import escape
from numbers import Real
from textwrap import wrap
from typing import Any, NamedTuple

import pandas as pd
from loguru import logger

from clearml_yolo.adapters.clearml.session import Task, invocation_resource
from clearml_yolo.adapters.evaluation.summaries import comparison_summary, confusion_values, curve_trace
from clearml_yolo.adapters.observability.tracing import trace_operation
from clearml_yolo.core.evaluation.schema import ConfusionMatrixPayload, PRCurve, ResultContext
from clearml_yolo.core.identity import ModelIdentity
from clearml_yolo.core.presentation import HumanSeriesRegistry, human_labels, human_text

ITERATION = 0


def _display_label(context: ResultContext, display_label: str | None) -> str:
    if display_label is not None:
        return human_text(display_label)
    name = context.model_identity.label if context.model_identity else "Current model"
    return f"{name} · {context.split}"


def _caption_annotation(caption: str) -> dict[str, Any]:
    # ClearML report_plotly replaces layout.title with series; annotations survive.
    return {
        "text": caption,
        "xref": "paper",
        "yref": "paper",
        "x": 0.5,
        "y": 1.02,
        "yanchor": "bottom",
        "font": {"size": 11},
        "showarrow": False,
    }


def _confusion_trace(
    matrix: ConfusionMatrixPayload,
    normalization: str,
    labels: Mapping[str, str],
) -> dict[str, Any]:
    counts = matrix.counts
    values, denominators = confusion_values(counts, normalization)
    hover = [
        [
            [count, denominator, "observed" if denominator else "no observations"]
            for count, denominator in zip(row, row_denominators, strict=True)
        ]
        for row, row_denominators in zip(counts, denominators, strict=True)
    ]
    trace: dict[str, Any] = {
        "type": "heatmap",
        "x": list(range(len(counts))),
        "y": list(range(len(counts))),
        "z": values,
        "customdata": hover,
        "text": [
            [f"True: {escape(labels[true])}<br>Predicted: {escape(labels[predicted])}" for predicted in matrix.labels]
            for true in matrix.labels
        ],
        "colorscale": "Blues",
        "hovertemplate": "%{text}<br>Count: %{customdata[0]}<br>Denominator: %{customdata[1]}"
        "<br>%{customdata[2]}<br>Value: %{z}<extra></extra>",
    }
    if normalization != "raw":
        trace.update(zmin=0, zmax=100, colorbar={"title": "Percent", "ticksuffix": "%"})
    return trace


@trace_operation("clearml.report_confusion_matrices")
def report_confusion_matrices(
    task: Task,
    context: ResultContext,
    matrix: ConfusionMatrixPayload,
    *,
    display_label: str | None = None,
) -> None:
    """Publish one heatmap with selectable normalizations of the exact same counts."""
    if task is None:
        return
    labels = human_labels(matrix.labels)
    axis = {
        "tickmode": "array",
        "tickvals": list(range(len(matrix.labels))),
        "ticktext": [escape(labels[label]) for label in matrix.labels],
    }
    modes = (("raw", "Counts"), ("row", "Row %"), ("column", "Column %"), ("global", "Overall %"))
    label = _display_label(context, display_label)
    caption = escape(label)
    data = [
        {**_confusion_trace(matrix, mode, labels), "visible": index == 0, "name": name}
        for index, (mode, name) in enumerate(modes)
    ]
    figure = {
        "data": data,
        "layout": {
            "title": caption,
            "annotations": [_caption_annotation(caption)],
            "margin": {"t": 120},
            "xaxis": {**axis, "title": "Predicted class"},
            "yaxis": {**axis, "title": "True class", "autorange": "reversed"},
            "updatemenus": [
                {
                    "type": "dropdown",
                    "active": 0,
                    "x": 0,
                    "y": 1.18,
                    "buttons": [
                        {
                            "label": name,
                            "method": "restyle",
                            "args": [{"visible": [i == index for i in range(len(modes))]}],
                        }
                        for index, (_, name) in enumerate(modes)
                    ],
                }
            ],
        },
    }
    task.get_logger().report_plotly(
        title="Confusion matrix",
        series=label,
        iteration=ITERATION,
        figure=figure,
    )


def _pr_trace(curve: PRCurve, class_name: str) -> dict[str, Any]:
    no_gt = curve.gt_count == 0
    trace = curve_trace(curve)
    ap50 = trace.ap50
    ap_caption = "unavailable" if ap50 is None else f"{ap50:.6g}"
    name = f"{escape(class_name)} · AP50={ap_caption} ({escape(curve.integration_method)})"
    if no_gt:
        name += " · No ground truth: recall unavailable"
    elif not trace.samples:
        name += " · No predictions"
    return {
        "type": "scatter",
        "mode": "lines+markers",
        "name": name,
        # A null gap keeps the legend visible in Plotly without plotting a point.
        "x": trace.recall or [None],
        "y": trace.precision or [None],
        "customdata": [list(point[2:]) for point in trace.samples],
        "meta": [escape(class_name), ap50, escape(curve.integration_method)],
        "hovertemplate": "Class: %{meta[0]}<br>AP50: %{meta[1]}<br>Method: %{meta[2]}"
        "<br>Recall: %{x}<br>Precision: %{y}<br>Confidence: %{customdata[0]}"
        "<br>Cumulative TP: %{customdata[1]}<br>Cumulative FP: %{customdata[2]}<extra></extra>",
    }


@trace_operation("clearml.report_pr_curves")
def report_pr_curves(
    task: Task,
    context: ResultContext,
    curves: Sequence[PRCurve],
    *,
    display_label: str | None = None,
) -> None:
    """Group current test PR classes; empty populations never invent operating points."""
    if task is None or context.split != "test":
        return
    label = _display_label(context, display_label)
    caption = f"{escape(label)} · IoU 0.50"
    annotations = [_caption_annotation(caption)]
    if not curves:
        annotations.append(
            {
                "text": "No classes available",
                "xref": "paper",
                "yref": "paper",
                "x": 0.5,
                "y": 0.5,
                "showarrow": False,
            }
        )
    labels = human_labels(curve.class_name for curve in curves)
    figure = {
        "data": [_pr_trace(curve, labels[curve.class_name]) for curve in curves],
        "layout": {
            "title": caption,
            "annotations": annotations,
            "margin": {"t": 90, "b": 80},
            "xaxis": {"title": "Recall", "range": [0, 1]},
            "yaxis": {"title": "Precision", "range": [0, 1]},
            "showlegend": True,
            "legend": {"title": {"text": "Class · AP50 (method)"}},
        },
    }
    task.get_logger().report_plotly(
        title="Precision-recall",
        series=label,
        iteration=ITERATION,
        figure=figure,
    )


POOLED_COLUMN = "is_pooled"
FAMILY_SIZE_KEY = "family_size"
TESTED_VALUE_NAME = "classes_tested"
EXCLUDED_VALUE_NAME = "classes_excluded"

# The verdict columns already encode BH significance *and* direction, so the sign of the
# delta is never re-derived here.
DEGRADED_VERDICT = "degraded"
IMPROVED_VERDICT = "improved"


class ComparedMetric(NamedTuple):
    """Where one tested metric's change lives in the comparison frame."""

    name: str
    delta_column: str
    adjusted_p_column: str
    verdict_column: str


# Every class contributes one hypothesis per metric to the BH family, so the adjusted
# p-value is per (class, metric) rather than per class.
COMPARED_METRICS = (
    ComparedMetric("precision", "precision_delta", "precision_p_bh", "precision_verdict"),
    ComparedMetric("recall", "recall_delta", "recall_p_bh", "recall_verdict"),
)


def _readable_frame(frame: pd.DataFrame) -> pd.DataFrame:
    strings = [value for row in frame.itertuples(index=False, name=None) for value in row if isinstance(value, str)]
    for axis in (frame.index, frame.columns):
        strings.extend(name for name in axis.names if isinstance(name, str))
        for level in range(axis.nlevels):
            strings.extend(value for value in axis.get_level_values(level) if isinstance(value, str))
    labels = human_labels(strings)

    def display(value: Any) -> Any:
        return labels[value] if isinstance(value, str) else value

    result = frame.copy(deep=True)
    for index in range(len(result.columns)):
        column = result.iloc[:, index]
        if any(isinstance(value, str) for value in column):
            result.isetitem(index, column.map(display, na_action="ignore").array)
    result = result.rename(columns=display, index=display)
    result.index = result.index.set_names([display(name) for name in result.index.names])
    result.columns = result.columns.set_names([display(name) for name in result.columns.names])
    return result


@trace_operation("clearml.report_table")
def report_table(
    task: Task,
    title: str,
    series: str,
    frame: pd.DataFrame,
    *,
    identities: Mapping[str, ModelIdentity] | None = None,
) -> None:
    """Publish a DataFrame as a ClearML table plot, skipping distributed workers."""
    if task is None:
        return
    display_frame = _readable_frame(frame)
    for role, identity in (identities or {}).items():
        display_frame[f"{human_text(role)}_model_name"] = identity.label
    options: dict[str, Any] = {}
    if identities:
        caption = "<br>".join(
            escape(line)
            for role, identity in identities.items()
            for line in wrap(f"{human_text(role)}: {identity.label}", width=100)
        )
        options["extra_layout"] = {
            "annotations": [_caption_annotation(caption)],
            "margin": {"t": max(120, 24 * (caption.count("<br>") + 1) + 20)},
        }
    task.get_logger().report_table(
        title=human_text(title),
        series=human_text(series),
        iteration=ITERATION,
        table_plot=display_frame,
        **options,
    )
    logger.debug("Reported table {}/{} ({} rows)", human_text(title), human_text(series), len(frame))


@trace_operation("clearml.report_scalars")
def report_scalars(task: Task, title: str, values: Mapping[str, float]) -> None:
    """Publish named values as one ClearML scalar plot, one series per name."""
    if task is None:
        return
    labels = invocation_resource(task, "clearml.report.scalar_labels", HumanSeriesRegistry)
    task_logger = task.get_logger()
    for series, value in values.items():
        displayed_title, displayed_series = labels.resolve(title, series)
        task_logger.report_scalar(
            title=displayed_title,
            series=displayed_series,
            value=float(value),
            iteration=ITERATION,
        )
    logger.debug("Reported {} scalars under {}", len(values), human_text(title))


def _comparison_values(rows: pd.DataFrame, is_pooled: "pd.Series[bool]") -> tuple[dict[str, float], int, int | None]:
    """Accept historical partial frames and publish only their available observations."""
    observations = pd.DataFrame({POOLED_COLUMN: is_pooled}, index=rows.index)
    verdicts = []
    deltas = []
    hypotheses: int | None = None
    for metric in COMPARED_METRICS:
        if metric.verdict_column in rows:
            observations[metric.verdict_column] = rows[metric.verdict_column].astype(object).fillna("")
            verdicts.append(metric.name)
        else:
            logger.warning(
                "Comparison rows have no {!r} column; skipping the {} verdict counts",
                metric.verdict_column,
                metric.name,
            )
            observations[metric.verdict_column] = ""
        if metric.adjusted_p_column in rows:
            adjusted = pd.to_numeric(rows[metric.adjusted_p_column], errors="coerce")
            observations[metric.adjusted_p_column] = adjusted
            hypotheses = (hypotheses or 0) + int(adjusted[~is_pooled].count())
        else:
            logger.warning(
                "Comparison rows have no {!r} column; the {} hypotheses are not counted",
                metric.adjusted_p_column,
                metric.name,
            )
            observations[metric.adjusted_p_column] = float("nan")
        if metric.delta_column in rows:
            observations[metric.delta_column] = pd.to_numeric(rows[metric.delta_column], errors="coerce")
            deltas.append(f"pooled_delta_{metric.name}")
        else:
            logger.warning(
                "Comparison rows have no {!r} column; skipping the pooled {} delta",
                metric.delta_column,
                metric.name,
            )
            observations[metric.delta_column] = float("nan")

    headline, degraded = comparison_summary(observations)
    names = [f"{direction}_{metric}" for direction in (DEGRADED_VERDICT, IMPROVED_VERDICT) for metric in verdicts]
    if hypotheses is not None:
        names.extend((TESTED_VALUE_NAME, EXCLUDED_VALUE_NAME))
    names.extend(deltas)
    return {name: headline[name] for name in names if name in headline}, len(degraded), hypotheses


@trace_operation("clearml.report_comparison")
def report_comparison(
    task: Task,
    split: str,
    rows: pd.DataFrame,
    methodology: Mapping[str, object],
) -> None:
    """Publish comparison headline values outside Plots; detailed reports stay artifacts."""
    if task is None:
        return

    if POOLED_COLUMN not in rows.columns:
        logger.warning(
            "Comparison rows have no {!r} column, so the pooled row cannot be told apart "
            "from the per-class ones; skipping the headline values",
            POOLED_COLUMN,
        )
        return

    is_pooled = rows[POOLED_COLUMN].eq(True).fillna(False).astype(bool)
    if not is_pooled.any():
        logger.warning(
            "No comparison row for split {!r} is flagged {!r}; the pooled deltas are not reported",
            split,
            POOLED_COLUMN,
        )
    headline, degraded_count, hypotheses = _comparison_values(rows, is_pooled)
    if degraded_count:
        logger.warning("Split {!r}: {} class(es) significantly degraded", split, degraded_count)

    declared_family_size = methodology.get(FAMILY_SIZE_KEY)
    if isinstance(declared_family_size, Real) and hypotheses is not None and float(declared_family_size) != hypotheses:
        logger.warning(
            "Methodology declares a BH family size of {} but the comparison rows carry {:.0f} adjusted p-value(s)",
            declared_family_size,
            hypotheses,
        )

    task_logger = task.get_logger()
    for name, value in headline.items():
        task_logger.report_single_value(name=f"{split}/{name}", value=value)
    logger.info("Split {!r}: reported {} headline single values to ClearML", split, len(headline))
