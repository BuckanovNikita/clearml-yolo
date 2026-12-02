"""Normalize prediction confidence at evaluation entry points."""

import numpy as np
import pandas as pd


def numeric_confidence(frame: pd.DataFrame) -> pd.DataFrame:
    """Return real, finite float32 scores in the closed interval [0, 1]."""
    if "confidence" not in frame:
        return frame  # The calling interface validates its required columns.
    source = frame["confidence"]
    message = "Predictions confidence must be numeric and finite in [0, 1] after conversion to float32."
    values = source.to_numpy()
    # Casting a NumPy complex scalar to float can silently discard its imaginary part.
    if values.dtype.kind == "c" or (
        values.dtype.kind == "O" and any(isinstance(value, (complex, np.complexfloating)) for value in values)
    ):
        raise ValueError(message)
    try:
        with np.errstate(over="ignore", under="ignore"):
            scores = values.astype(np.float32, copy=False)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(message) from exc
    if not np.isfinite(scores).all() or ((scores < 0) | (scores > 1)).any():
        raise ValueError(message)
    return frame if source.dtype == np.dtype(np.float32) else frame.assign(confidence=scores)
