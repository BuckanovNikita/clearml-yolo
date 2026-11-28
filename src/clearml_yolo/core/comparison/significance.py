"""Compatibility entry points for paired statistics and their CY result records."""

from clearml_yolo.adapters.evaluation.comparison import (
    adjust_benjamini_hochberg,
    bootstrap_precision_delta,
    bootstrap_recall_delta,
    mcnemar_recall,
)
from clearml_yolo.core.comparison.results import (
    BHResult,
    TestResult,
    validate_q,
)

__all__ = [
    "BHResult",
    "TestResult",
    "adjust_benjamini_hochberg",
    "bootstrap_precision_delta",
    "bootstrap_recall_delta",
    "mcnemar_recall",
    "validate_q",
]
