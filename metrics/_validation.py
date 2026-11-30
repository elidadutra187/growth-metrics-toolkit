"""Shared validation for finite, nonnegative observations."""

import math
from numbers import Real


def number(value, name, *, positive=False, integer=False, maximum=None):
    if (
        isinstance(value, bool)
        or not isinstance(value, Real)
        or not math.isfinite(value)
        or value < 0
        or (positive and value == 0)
        or (integer and int(value) != value)
        or (maximum is not None and value > maximum)
    ):
        raise ValueError(f"{name} is outside its valid finite numeric domain.")
    return value


def ratio(numerator, denominator, digits=2):
    return round(numerator / denominator, digits) if denominator > 0 else None
