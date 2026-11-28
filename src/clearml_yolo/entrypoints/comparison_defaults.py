"""Compose the default numerical adapter for a manually constructed workflow bundle."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from clearml_yolo.application.ports import PairedComparisonEngine


def default_comparison() -> "PairedComparisonEngine":
    from clearml_yolo.adapters.evaluation import comparison

    return comparison
