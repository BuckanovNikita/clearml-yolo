"""Preserve frame indices when a Python caller supplies source-typed confidences."""

import pandas as pd
from pandas.api.types import is_numeric_dtype


def numeric_confidence(frame: pd.DataFrame) -> pd.DataFrame:
    """Rank and threshold accepted string scores numerically, on a separate frame."""
    if "confidence" not in frame or is_numeric_dtype(frame["confidence"]):
        return frame
    scores = frame["confidence"]
    if not any(isinstance(score, str) for score in scores):
        return frame
    try:
        # Keep Decimal, Fraction and other already-numeric objects in their
        # original representation even when the column also contains strings.
        values = [float(score) if isinstance(score, str) else score for score in scores]
    except (TypeError, ValueError):
        # The producer validates invalid scores and provides its public diagnostic.
        return frame
    return frame.assign(confidence=pd.Series(values, index=scores.index, dtype=object))
