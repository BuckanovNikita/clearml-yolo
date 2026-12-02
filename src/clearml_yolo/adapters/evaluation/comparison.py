"""Paired tests and multiplicity adjustment supplied by digital-metrics."""

from collections.abc import Callable, Sequence

import digital_metrics as dm
import pandas as pd
from digital_metrics import comparison as numerical

from clearml_yolo.core.comparison.results import BHResult, TestResult
from clearml_yolo.core.comparison.tables import (
    NO_GROUND_TRUTH,
    NO_PREDICTIONS,
    UNKNOWN_TO_BASELINE,
    UNKNOWN_TO_BOTH,
    UNKNOWN_TO_CANDIDATE,
    ComparisonTables,
    build_comparison_rows_with_statistics,
)
from clearml_yolo.core.evaluation.models import SplitOutcome


class DefaultStatistics:
    def test_pair(
        self,
        baseline: SplitOutcome,
        candidate: SplitOutcome,
        class_name: str | None,
        images: Sequence[str],
        *,
        iterations: int,
        seed: int,
        diagnostic: Callable[[str], None] | None,
    ) -> tuple[TestResult, TestResult, TestResult]:
        baseline_gt, baseline_preds = baseline.gt_status, baseline.pred_status
        candidate_gt, candidate_preds = candidate.gt_status, candidate.pred_status
        if class_name is not None:
            baseline_gt = baseline_gt[baseline_gt["instance_label"] == class_name]
            baseline_preds = baseline_preds[baseline_preds["instance_label"] == class_name]
            candidate_gt = candidate_gt[candidate_gt["instance_label"] == class_name]
            candidate_preds = candidate_preds[candidate_preds["instance_label"] == class_name]
        result = numerical.compare_paired(
            baseline_gt,
            baseline_preds,
            candidate_gt,
            candidate_preds,
            images,
            iterations=iterations,
            seed=seed,
            diagnostic=diagnostic,
        ).pooled
        return (
            TestResult.model_validate(result.precision.model_dump()),
            TestResult.model_validate(result.recall_interval.model_dump()),
            TestResult.model_validate(result.recall.model_dump()),
        )

    def adjust(self, p_values: Sequence[float], q: float) -> list[float]:
        return list(numerical.adjust_benjamini_hochberg(p_values, q).adjusted_p_values)


def _empty_status_columns(frame: pd.DataFrame, required: tuple[str, ...]) -> pd.DataFrame:
    """Give legacy zero-row tables the schema required by the producer."""
    if len(frame.index) or all(column in frame for column in required):
        return frame
    return frame.reindex(columns=[*frame.columns, *(column for column in required if column not in frame)])


def compare_outcomes(
    baseline: SplitOutcome,
    candidate: SplitOutcome,
    *,
    thresholds_baseline: dict[str, float],
    thresholds_candidate: dict[str, float],
    images: Sequence[str],
    baseline_classes: set[str] | None = None,
    candidate_classes: set[str] | None = None,
    q: float = 0.05,
    iterations: int = 10_000,
    seed: int = 0,
    observe_class: Callable[[str | None], None] | None = None,
    diagnostic: Callable[[str], None] | None = None,
    summary: Callable[[str], None] | None = None,
) -> ComparisonTables:
    """Translate the producer's scientific tables to the published CY vocabulary."""
    scored = [
        dm.ScoredOutcome(
            {name: dm.ClassCounts(count.tp, count.fp, count.fn) for name, count in outcome.counts.items()},
            _empty_status_columns(outcome.gt_status, ("gt_index", "image_name", "instance_label", "detected")),
            _empty_status_columns(outcome.pred_status, ("pred_index", "image_name", "instance_label", "is_tp")),
        )
        for outcome in (baseline, candidate)
    ]
    # The historical direct API also accepts observations outside its bootstrap
    # scope and reports their removal. The released full protocol requires a common scope.
    if len(set(images)) != len(images) or any(
        not frame["image_name"].isin(images).all()
        for outcome in scored
        for frame in (outcome.gt_status, outcome.pred_status)
    ):
        return build_comparison_rows_with_statistics(
            baseline,
            candidate,
            statistics=DefaultStatistics(),
            thresholds_baseline=thresholds_baseline,
            thresholds_candidate=thresholds_candidate,
            images=images,
            baseline_classes=baseline_classes,
            candidate_classes=candidate_classes,
            q=q,
            iterations=iterations,
            seed=seed,
            observe_class=observe_class,
            diagnostic=diagnostic,
            summary=summary,
        )
    result = dm.compare_outcomes(
        scored[0],
        scored[1],
        thresholds_baseline=thresholds_baseline,
        thresholds_candidate=thresholds_candidate,
        images=images,
        baseline_classes=baseline_classes,
        candidate_classes=candidate_classes,
        q=q,
        iterations=iterations,
        seed=seed,
        observe_class=observe_class,
        diagnostic=diagnostic,
        summary=summary,
    )
    reasons = {
        "no_ground_truth": NO_GROUND_TRUTH,
        "no_predictions": NO_PREDICTIONS,
        "unknown_to_baseline": UNKNOWN_TO_BASELINE,
        "unknown_to_candidate": UNKNOWN_TO_CANDIDATE,
        "unknown_to_both": UNKNOWN_TO_BOTH,
    }
    methodology_labels = {
        "image_bootstrap": "bootstrap по изображениям (доверительный интервал и p-value)",
        "exact_mcnemar_image_bootstrap_interval": "точный тест Макнемара (p-value), bootstrap (интервал)",
        "benjamini_hochberg": "Benjamini-Hochberg по всем гипотезам сплита",
    }
    methodology = dict(result.methodology)
    for key in ("precision_test", "recall_test", "multiple_testing"):
        methodology[key] = methodology_labels[str(methodology[key])]
    excluded = result.excluded.copy()
    if not excluded.empty:
        excluded["reason"] = excluded["reason"].map(reasons.__getitem__)
    return ComparisonTables(result.rows, excluded, methodology)


def mcnemar_recall(
    baseline_detected: pd.Series,
    candidate_detected: pd.Series,
    *,
    diagnostic: Callable[[str], None] | None = None,
) -> TestResult:
    result = numerical.mcnemar_recall(baseline_detected, candidate_detected, diagnostic=diagnostic)
    return TestResult.model_validate(result.model_dump())


def bootstrap_precision_delta(
    baseline_pred_status: pd.DataFrame,
    candidate_pred_status: pd.DataFrame,
    images: Sequence[str],
    *,
    iterations: int = 10_000,
    seed: int = 0,
    diagnostic: Callable[[str], None] | None = None,
) -> TestResult:
    result = numerical.bootstrap_precision_delta(
        baseline_pred_status, candidate_pred_status, images, iterations=iterations, seed=seed, diagnostic=diagnostic
    )
    return TestResult.model_validate(result.model_dump())


def bootstrap_recall_delta(
    baseline_gt_status: pd.DataFrame,
    candidate_gt_status: pd.DataFrame,
    images: Sequence[str],
    *,
    iterations: int = 10_000,
    seed: int = 0,
    diagnostic: Callable[[str], None] | None = None,
) -> TestResult:
    result = numerical.bootstrap_recall_delta(
        baseline_gt_status, candidate_gt_status, images, iterations=iterations, seed=seed, diagnostic=diagnostic
    )
    return TestResult.model_validate(result.model_dump())


def adjust_benjamini_hochberg(p_values: Sequence[float], q: float = 0.05) -> BHResult:
    result = numerical.adjust_benjamini_hochberg(p_values, q)
    return BHResult.model_validate(result.model_dump())
