"""Preserve frame indices when a Python caller supplies source-typed confidences."""

import numpy as np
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


def nms_confidence(frame: pd.DataFrame) -> pd.DataFrame:
    """Provide unsigned scores that the pinned NMS can negate without overflow."""
    scores = frame.get("confidence")
    if scores is None:
        return frame
    # Inspect the array that the producer sorts. A categorical can expose unsigned values
    # here, and an object array can hold individual unsigned NumPy scalars.
    values = scores.to_numpy()
    if values.dtype.kind == "u":
        # The only valid integer scores (0 and 1) are exact in float64.
        return frame.assign(confidence=values.astype(float))
    if values.dtype.kind == "O" and any(isinstance(value, np.unsignedinteger) for value in values):
        keys = [int(value) if isinstance(value, np.unsignedinteger) else value for value in values]
        return frame.assign(confidence=pd.Series(keys, index=scores.index, dtype=object))
    return frame
