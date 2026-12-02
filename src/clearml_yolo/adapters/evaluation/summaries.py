"""Translate persisted CY observations into the public digital-metrics summary APIs."""

from collections import defaultdict
from collections.abc import Iterable, Sequence
from typing import NamedTuple, Protocol

import digital_metrics as dm
import pandas as pd

from clearml_yolo.core.evaluation.payload import EvaluationMatchStatus, EvaluationPayload, EvaluationReport
from clearml_yolo.core.evaluation.schema import PRCurve


class MatchStatus(NamedTuple):
    # Imported evaluations may explicitly record an FP even when both labels agree.
    type: EvaluationMatchStatus
    gt_label: str
    pred_label: str


class _Rates(Protocol):
    precision: float
    recall: float
    fscore: float
    support: int


class MatchReport(NamedTuple):
    counts: tuple[int, int, int]
    report: dict[str, dict[str, float | int]]
    accuracy: float


def _report_row(rates: _Rates) -> dict[str, float | int]:
    return {"precision": rates.precision, "recall": rates.recall, "f1-score": rates.fscore, "support": rates.support}


def match_report(
    matches: Iterable[MatchStatus], classes: Sequence[str] | None = None, beta: float = 1.0
) -> MatchReport:
    """Summarize exactly the selected view and preserve the SDK's report keys."""
    if classes is None:
        matches = tuple(matches)
        classes = list(dict.fromkeys(match.gt_label if match.type == "FN" else match.pred_label for match in matches))
    summary = dm.summarize_matches(matches, classes, beta=beta)
    rows = {name: _report_row(rates) for name, rates in summary.by_class.items()}
    rows["micro avg"] = _report_row(summary.micro)
    rows["macro avg"] = _report_row(summary.macro)
    rows["weighted avg"] = _report_row(summary.weighted)
    return MatchReport((summary.total.tp, summary.total.fp, summary.total.fn), rows, summary.accuracy)


def sample_counts(payloads: Sequence[EvaluationPayload]) -> dict[str, tuple[int, int, int]]:
    """Count box statuses for every evaluated image, including images without boxes."""
    statuses: dict[str, list[MatchStatus]] = defaultdict(list)
    images = set()
    for payload in payloads:
        images.update(payload.image_names)
        for box in payload.predictions:
            if box.status in ("TP", "FP"):
                statuses[box.image_name].append(MatchStatus(box.status, box.label, box.label))
        for box in payload.ground_truth:
            if box.status == "FN":
                statuses[box.image_name].append(MatchStatus("FN", box.label, box.label))
    return {image: match_report(statuses[image]).counts for image in images}


def selected_mean_ap(report: EvaluationReport, classes: Sequence[str]) -> float | None:
    mean: float | None = dm.mean_available_ap(
        report.average_precisions[name].ap50_95 for name in classes if name in report.average_precisions
    )
    return mean


class CurveTrace(NamedTuple):
    class_name: str
    ap50: float | None
    samples: list[tuple[float, float, float, int, int]]

    @property
    def recall(self) -> list[float]:
        return [point[0] for point in self.samples]

    @property
    def precision(self) -> list[float]:
        return [point[1] for point in self.samples]

    @property
    def confidence(self) -> list[float]:
        return [point[2] for point in self.samples]


def curve_trace(curve: PRCurve) -> CurveTrace:
    trace = dm.pr_trace(dm.PRObservation(**curve.model_dump()))
    return CurveTrace(trace.class_name, trace.ap50, trace.samples)


def confusion_values(matrix: list[list[int]], mode: str) -> tuple[list[list[int | float]], list[list[int]]]:
    normalized = dm.normalize_confusion(matrix, mode)
    return normalized.values, normalized.denominators  # noqa: PD011 - producer ConfusionValues record


def comparison_summary(rows: pd.DataFrame) -> tuple[dict[str, float], pd.DataFrame]:
    summary = dm.summarize_comparison(rows)
    return summary.headline, summary.degraded
