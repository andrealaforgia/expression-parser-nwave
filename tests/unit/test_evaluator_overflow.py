"""Unit pin for the D15 overflow policy at the evaluator level.

Slice-02 includes the math.isfinite check after every arithmetic step
(feature-delta D15); no slice-02 AT can reach it with the operators and
integer literals available, so this inner-loop test keeps the branch
test-backed. Drives the public API only.
"""

from __future__ import annotations

import pytest

import expression_parser
from expression_parser import ExpressionOverflowError

_NEAR_DOUBLE_MAX = "1" + "0" * 308  # 1e308, just under IEEE-754 DBL_MAX


@pytest.mark.unit
def test_arithmetic_step_overflowing_double_range_raises_typed_overflow_error() -> None:
    # covers: D15 — non-finite step result is a typed error, never Infinity
    with pytest.raises(ExpressionOverflowError):
        expression_parser.calculate(f"{_NEAR_DOUBLE_MAX} * 10")
