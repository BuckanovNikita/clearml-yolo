"""Paired tests and multiplicity adjustment supplied by digital-metrics."""

from collections.abc import Callable, Sequence

import pandas as pd
from digital_metrics import comparison as numerical

from clearml_yolo.core.comparison.results import BHResult, TestResult
from clearml_yolo.core.comparison.tables import (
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
    """Keep eligibility, family and pooled policy local; compute tests upstream."""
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
