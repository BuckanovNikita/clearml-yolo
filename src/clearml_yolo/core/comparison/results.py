"""Paired numerical evidence and significance threshold policy."""

import math

from pydantic import BaseModel


class TestResult(BaseModel):
    """The observed delta, its p-value, its interval and its sample sizes.

    ``ci_lower``/``ci_upper`` are ``None`` when the producer yields no interval
    (McNemar) or when no resample was usable. ``p_value`` is NaN when the producer
    yields no p-value (the recall bootstrap) or when the test is undefined.

    ``n_baseline``/``n_candidate`` count aligned ground-truth boxes for McNemar,
    prediction rows for the precision bootstrap and ground-truth rows for the recall
    bootstrap.
    """

    delta: float
    p_value: float
    ci_lower: float | None = None
    ci_upper: float | None = None
    n_baseline: int
    n_candidate: int


class BHResult(BaseModel):
    """Benjamini-Hochberg output, aligned element-wise to the input p-values."""

    adjusted_p_values: list[float]
    rejected: list[bool]
    q: float = 0.05


# Preserve qualified type names in public signatures and pickles across versions.
TestResult.__module__ = "clearml_yolo.core.comparison.significance"
BHResult.__module__ = "clearml_yolo.core.comparison.significance"


def validate_q(q: float) -> None:
    """Reject unsupported false discovery probabilities before computation."""
    if not math.isfinite(q) or not 0 <= q <= 1:
        raise ValueError("q must be a finite probability in [0, 1]")
