"""Preserve frame indices when a Python caller supplies source-typed confidences."""

from fractions import Fraction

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


def _boxed_nms_key(value: object) -> object:
    """Compare NumPy scalars at their represented value with other numeric types."""
    if isinstance(value, np.longdouble):
        return Fraction(*value.as_integer_ratio())
    if isinstance(value, (np.integer, np.floating)):
        return value.item()
    return value


def nms_confidence(frame: pd.DataFrame) -> pd.DataFrame:
    """Provide unsigned scores that the pinned NMS can negate without overflow."""
    scores = frame["confidence"]
    # Inspect the array that the producer sorts. A categorical can expose unsigned values
    # here, and an object array can hold individual unsigned NumPy scalars.
    values = scores.to_numpy()
    if values.dtype.kind == "u":
        # The only valid integer scores (0 and 1) are exact in float64.
        return frame.assign(confidence=values.astype(float))
    if values.dtype.kind != "O":
        return frame
    unsigned = [isinstance(value, np.unsignedinteger) for value in values]
    if not any(unsigned):
        return frame

    # Rank before negation: under the caller's decimal context, -Decimal can
    # round two distinct scores to the same value.
    images = frame["image_name"]
    affected = images.isin(images[unsigned])
    keys = scores.astype(object).copy()
    population = keys[affected]
    exact = [_boxed_nms_key(value) for value in population]
    positive = pd.Series(exact, index=population.index, dtype=object)
    keys.loc[affected] = positive.groupby(images[affected], sort=False).rank(method="dense", pct=True)
    return frame.assign(confidence=keys)
