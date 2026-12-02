"""Normalize prediction confidence at evaluation entry points."""

import warnings

import numpy as np
import pandas as pd


def numeric_confidence(frame: pd.DataFrame) -> pd.DataFrame:
    """Return real, finite float32 scores in the closed interval [0, 1]."""
    if "confidence" not in frame:
        return frame  # The calling interface validates its required columns.
    source = frame["confidence"]
    message = "Predictions confidence must be numeric and finite in [0, 1] after conversion to float32."
    try:
        # Treat NumPy's lossy complex-to-real warning as a conversion failure.
        with warnings.catch_warnings(), np.errstate(over="ignore"):
            warnings.simplefilter("error", np.exceptions.ComplexWarning)
            scores = source.to_numpy(dtype=np.float32)
    except (TypeError, ValueError, OverflowError, np.exceptions.ComplexWarning) as exc:
        raise ValueError(message) from exc
    if not np.isfinite(scores).all() or ((scores < 0) | (scores > 1)).any():
        raise ValueError(message)
    return frame if source.dtype == np.dtype(np.float32) else frame.assign(confidence=scores)
