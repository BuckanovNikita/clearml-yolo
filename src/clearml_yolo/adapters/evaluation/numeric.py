"""Preserve frame indices when a Python caller supplies source-typed confidences."""

from fractions import Fraction
from numbers import Rational, Real
from typing import Any

import numpy as np
import pandas as pd
from pandas.api.types import is_numeric_dtype

from clearml_yolo.adapters.evaluation.binary_confidence import DIRECT_EXPANSION_BITS, TinyBinaryConfidence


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


def _libmp_nms_key(value: Real, binary: tuple[int, int, int, int]) -> Fraction | TinyBinaryConfidence:
    """Recover the exact dyadic without expanding an underflowed exponent."""
    sign, mantissa, exponent, _ = binary
    signed = -int(mantissa) if sign else int(mantissa)
    if signed and not float(value):
        return TinyBinaryConfidence(value, signed, exponent)
    return Fraction(signed << max(0, exponent), 1 << max(0, -exponent))


def _sum_nms_key(expr: Any) -> object:  # noqa: ANN401 -- called by SymPy for an Add node
    terms = [(term, coeff) for term, coeff in expr.as_coefficients_dict().items() if coeff]
    if len(terms) == 1 and terms[0][1] == 1 and terms[0][0].is_Pow:
        # Keep a compact power intact when the other terms cancel exactly.
        return terms[0][0]
    # Match the pinned NMS negation that simplifies nested signs and constants.
    legacy_key = -expr
    return -legacy_key


def _exact_symbolic_key(expr: Any) -> object:  # noqa: ANN401 -- optional SymPy expression interface
    if expr.is_Pow and (expr.exp.is_number is not True or abs(complex(expr.exp)) > DIRECT_EXPANSION_BITS):
        # Keep the original factored base: even an unevaluated power of a
        # simplified rational can allocate its denominator during comparison.
        return expr
    if expr.is_Float:
        sign, mantissa, exponent, _ = expr._mpf_
        # A stored Float is dyadic. Lift it exactly before rebuilding a parent,
        # without expanding a compact exponent into a giant numerator/denominator.
        if abs(exponent) <= max(DIRECT_EXPANSION_BITS, int(mantissa).bit_length()):
            signed = -int(mantissa) if sign else int(mantissa)
            return Fraction(signed << max(0, exponent), 1 << max(0, -exponent))
        return expr
    args = tuple(_exact_symbolic_key(arg) for arg in expr.args)
    if any(new is not old for new, old in zip(args, expr.args, strict=True)):
        # Keep powers and products compact when a cancellation changes a child.
        expr = expr.func(*args, evaluate=False)
    return _sum_nms_key(expr) if expr.is_Add else expr


def _boxed_nms_key(value: object) -> object:
    """Use interoperable exact keys for the real scalars accepted by the producer."""
    if isinstance(value, np.longdouble):
        return Fraction(*value.as_integer_ratio())
    if isinstance(value, (np.integer, np.floating)):
        return value.item()
    if isinstance(value, Rational):
        return Fraction(int(value.numerator), int(value.denominator))
    if isinstance(value, Real):
        # SymPy Float and mpmath mpf expose their exact libmp representation.
        binary = getattr(value, "_mpf_", None)
        if binary is not None:
            return _libmp_nms_key(value, binary)
    if getattr(value, "is_number", False) is True and callable(as_expr := getattr(value, "as_expr", None)):
        expr = as_expr()
        if expr.is_Add and any(atom.is_Float for atom in expr.atoms()):
            # A top-level sum historically receives native SymPy negation in NMS.
            value = _sum_nms_key(expr)
        else:
            value = _exact_symbolic_key(expr)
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
    unsigned = np.fromiter((isinstance(value, np.unsignedinteger) for value in values), dtype=bool, count=len(values))
    if not unsigned.any():
        return frame

    keys = values.copy()
    for group in frame.groupby("image_name", sort=False).indices.values():
        positions = np.asarray(group)
        if unsigned[positions].any():
            # Reverse before and after the stable ascending sort as in producer
            # NMS. This preserves first-occurrence priority without negating or
            # requiring equality between heterogeneous source values.
            reverse = positions[::-1]
            exact = np.asarray([_boxed_nms_key(value) for value in values[reverse]], dtype=object)
            order = reverse[np.argsort(exact, kind="stable")[::-1]]
            keys[order] = np.linspace(1.0, 0.0, len(order))
    return frame.assign(confidence=pd.Series(keys, index=scores.index, dtype=object))
