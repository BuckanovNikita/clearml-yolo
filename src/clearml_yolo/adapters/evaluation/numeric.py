"""Preserve frame indices when a Python caller supplies source-typed confidences."""

import pandas as pd
from pandas.api.types import is_numeric_dtype


def numeric_confidence(frame: pd.DataFrame) -> pd.DataFrame:
    """Rank and threshold accepted string scores numerically, on a separate frame."""
    if "confidence" not in frame or is_numeric_dtype(frame["confidence"]):
        return frame
    try:
        scores = frame["confidence"].astype(float)
    except (TypeError, ValueError):
        # The producer validates invalid scores and provides its public diagnostic.
        return frame
    return frame.assign(confidence=scores)
