"""Bounded comparisons for binary NMS keys below binary64 range.

Adapted from digital-metrics v0.9.1, digital_metrics/_binary_confidence.py.
The pinned 0.7.0 release predates these exact comparisons.

Copyright Wasil Kas. Permission is hereby granted, free of charge, to any person
obtaining a copy of this software and associated documentation files (the
"Software"), to deal in the Software without restriction, including without
limitation the rights to use, copy, modify, merge, publish, distribute,
sublicense, and/or sell copies of the Software, and to permit persons to whom
the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

from collections.abc import Callable
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from numbers import Real
from typing import Any

# Allow 2 KiB for directly materializing binary scales from compact inputs.
DIRECT_EXPANSION_BITS = 16_384


def _compare_scaled(left: int, shift: int, right: int) -> int:
    """Compare two positive integers, with a binary exponent on the left."""
    bits = left.bit_length() + shift - right.bit_length()
    if bits:
        return 1 if bits > 0 else -1
    # Equal leading bits bound the shift by the operands' existing sizes.
    left <<= max(shift, 0)
    right <<= max(-shift, 0)
    return (left > right) - (left < right)


def _compare_decimal(mantissa: int, exponent: int, other: Decimal) -> int:
    """Compare a tiny positive dyadic with a positive finite Decimal."""
    _, digits, exponent_ten = other.as_tuple()
    power = int(exponent_ten)
    if power >= 0:
        return -1
    coefficient = int(Decimal((0, digits, 0)))
    # m * 2**e versus c / 10**k becomes (m * 5**k) * 2**(e+k) versus c.
    # Bound 5**k by its leading bits so even trillion-place exponents stay compact.
    k = -power
    precision = max(64, coefficient.bit_length())
    while True:
        lower = upper = 1
        scale = exponent + k
        discarded = 0
        for bit in f"{k:b}":
            factor = 5 if bit == "1" else 1
            lower = lower * lower * factor
            upper = upper * upper * factor
            cut = max(0, upper.bit_length() - precision)
            lower >>= cut
            upper = -(-upper >> cut)
            discarded = 2 * discarded + cut
        scale += discarded
        low = _compare_scaled(mantissa * lower, scale, coefficient)
        if lower == upper:
            return low
        if low >= 0:
            return 1
        if _compare_scaled(mantissa * upper, scale, coefficient) <= 0:
            return -1
        precision *= 2


def _compare_symbolic(left: int, shift: int, as_expr: Callable[[], Any]) -> int:
    """Compare a stored dyadic with a real SymPy expression at its native interface."""
    symbol = as_expr()
    # Preserve the stored mantissa independently of the active mpmath precision.
    if -shift <= max(DIRECT_EXPANSION_BITS, left.bit_length()):
        # Limit extra denominator storage to 2 KiB or the input mantissa size.
        dyadic = Fraction(left, 1 << -shift)
        return int(bool(dyadic > symbol)) - int(bool(dyadic < symbol))
    # Strict evalf supplies accurate significant digits even below binary64
    # range. Compare with conservative dyadic bounds on that approximation.
    digits = max(32, left.bit_length() // 3 + 16)
    approx = symbol.evalf(digits, strict=True)
    if approx.is_zero:
        return -1 if left < 0 else 1
    sign, mantissa, exponent, bits = approx._mpf_
    if (left < 0) != bool(sign):
        return -1 if left < 0 else 1
    # Normalise short mantissas (e.g. a power of two) before adding
    # the error allowance. 3 bits per decimal digit leaves guard bits.
    padding = max(0, 3 * digits - bits)
    center = int(mantissa) << padding
    error = 1 << max(0, center.bit_length() - 3 * digits + 4)
    scale = shift - int(exponent) + padding
    if _compare_scaled(abs(left), scale, center + error) > 0:
        return -1 if left < 0 else 1
    if _compare_scaled(abs(left), scale, center - error) < 0:
        return 1 if left < 0 else -1
    # Resolve remaining close or equal values by monotonic roots. Taking
    # each root separately keeps an exact symbolic power of two compact.
    degree = Fraction(1, -shift)
    left_root = (abs(left) * (symbol**0)) ** degree
    right_root = 2 * (-symbol if left < 0 else symbol) ** degree
    order = int(bool(left_root > right_root)) - int(bool(left_root < right_root))
    return -order if left < 0 else order


@dataclass(frozen=True, eq=False)
class TinyBinaryConfidence:
    """Compare a nonzero binary real below float64 range without expanding its exponent."""

    source: Real
    mantissa: int
    exponent: int

    def _compare(self, other: object) -> int | None:
        left = self.mantissa
        shift = self.exponent
        if isinstance(other, TinyBinaryConfidence):
            right = other.mantissa
            shift -= other.exponent
        elif isinstance(other, Decimal) and other:
            if (left < 0) != other.is_signed():
                return -1 if left < 0 else 1
            order = _compare_decimal(abs(left), shift, other.copy_abs())
            return -order if left < 0 else order
        elif isinstance(other, (int, float, Fraction, Decimal)):
            right, denominator = other.as_integer_ratio()
            left *= denominator
        elif getattr(other, "is_number", False) is True and callable(as_expr := getattr(other, "as_expr", None)):
            return _compare_symbolic(left, shift, as_expr)
        else:
            return None
        if not right or (left < 0) != (right < 0):
            return -1 if left < 0 else 1
        order = _compare_scaled(abs(left), shift, abs(right))
        return -order if left < 0 else order

    def __lt__(self, other: object) -> bool:
        comparison = self._compare(other)
        # Symbolic peers can implement native ordering with the original real.
        return bool(self.source < other) if comparison is None else comparison < 0

    def __gt__(self, other: object) -> bool:
        comparison = self._compare(other)
        # Python dispatches to the peer's reflected comparison for these numeric objects.
        return bool(self.source > other) if comparison is None else comparison > 0  # type: ignore[operator]
