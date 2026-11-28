"""Compatibility entry points for a cold direct call to the configured comparison."""

from collections.abc import Callable, Sequence

from clearml_yolo.adapters.evaluation.comparison import DefaultStatistics, compare_outcomes
from clearml_yolo.core.comparison import tables
from clearml_yolo.core.comparison.tables import (
    DEGRADED,
    IMPROVED,
    NO_GROUND_TRUTH,
    NO_PREDICTIONS,
    NOT_SIGNIFICANT,
    POOLED_FLAG,
    UNAVAILABLE,
    UNKNOWN_TO_BASELINE,
    UNKNOWN_TO_BOTH,
    UNKNOWN_TO_CANDIDATE,
    ComparisonStatistics,
    ComparisonTables,
)
from clearml_yolo.core.evaluation.models import SplitOutcome

__all__ = [
    "DEGRADED",
    "IMPROVED",
    "NOT_SIGNIFICANT",
    "NO_GROUND_TRUTH",
    "NO_PREDICTIONS",
    "POOLED_FLAG",
    "UNAVAILABLE",
    "UNKNOWN_TO_BASELINE",
    "UNKNOWN_TO_BOTH",
    "UNKNOWN_TO_CANDIDATE",
    "ComparisonStatistics",
    "ComparisonTables",
    "build_comparison_rows",
    "build_comparison_rows_with_statistics",
]


def build_comparison_rows(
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
    """Compare two scored outcomes of one split, class by class and then pooled.

    ``baseline_classes``/``candidate_classes`` are the checkpoints' own vocabularies. A
    class one model cannot predict retains the supporting model's metrics and missing
    values for the other model. Statistical tests and pooled statistics use only shared
    eligible classes; exclusions explain noncomparability rather than hide metrics.
    ``observe_class`` receives each class before computation and None after the
    class loop; diagnostics are warnings and the final summary is informational.
    """
    return compare_outcomes(
        baseline,
        candidate,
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


def build_comparison_rows_with_statistics(
    baseline: SplitOutcome,
    candidate: SplitOutcome,
    *,
    statistics: ComparisonStatistics | None,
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
    return tables.build_comparison_rows_with_statistics(
        baseline,
        candidate,
        statistics=DefaultStatistics() if statistics is None else statistics,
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
