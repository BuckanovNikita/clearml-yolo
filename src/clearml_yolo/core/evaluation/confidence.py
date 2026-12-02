"""Prediction confidence shared by scoring and source evidence."""

import numpy as np
import numpy.typing as npt
import pandas as pd


def _is_real_score_scalar(value: object) -> bool:
    """Check the observed scalar before a NumPy cast can drop a mask or type."""
    if isinstance(value, np.ndarray):
        if value.ndim != 0 or np.ma.is_masked(value):
            return False
        value = value[()]
        if isinstance(value, np.ndarray):
            return False
    scalar = np.asarray(value)
    return scalar.ndim == 0 and scalar.dtype.kind not in "cmMV"


def prediction_confidence(scores: pd.Series) -> npt.NDArray[np.float32]:
    """Convert observed rows to float32 probabilities in their original order."""
    message = "Predictions confidence must be numeric and finite in [0, 1] after float32 conversion."
    values = scores.to_numpy()
    if scores.dtype.kind in "cmMV" or values.dtype.kind in "cmMV":
        raise ValueError(message)
    if values.dtype.kind == "O" and not all(_is_real_score_scalar(value) for value in values):
        raise ValueError(message)
    try:
        with np.errstate(over="ignore", under="ignore"):
            result = values.astype(np.float32, copy=False)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(message) from exc
    if not np.isfinite(result).all() or ((result < 0) | (result > 1)).any():
        raise ValueError(message)
    return result
