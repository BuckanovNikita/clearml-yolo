"""Normalize prediction confidence at evaluation entry points."""

from collections.abc import Callable

import numpy as np
import numpy.typing as npt
import pandas as pd
from digital_metrics import validation

prediction_confidence: Callable[[pd.Series], npt.NDArray[np.float32]] = validation.prediction_confidence


def numeric_confidence(frame: pd.DataFrame) -> pd.DataFrame:
    """Return real, finite float32 scores in the closed interval [0, 1]."""
    if "confidence" not in frame:
        return frame  # The calling interface validates its required columns.
    source = frame["confidence"]
    scores = prediction_confidence(source)
    return frame if source.dtype == np.dtype(np.float32) else frame.assign(confidence=scores)
