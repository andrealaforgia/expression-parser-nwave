"""SPEC 6 NFR probes (KPI 4) — DISTILL-owned, slice-06.

Drives ONLY the public API. Limits per D14: MAX_SOURCE_LENGTH = 10_000,
MAX_NESTING_DEPTH = 100 (inclusive); beyond -> typed ExpressionSyntaxError
("expression too complex"), NEVER a RecursionError / interpreter crash.
Performance budget per SPEC 6: parsing + evaluating a 1000-character
expression completes in well under 10 ms (median over repeated runs).
"""

from __future__ import annotations

import time

import pytest

import expression_parser
from expression_parser import ExpressionError

pytestmark = pytest.mark.unit


def test_1000_char_formula_well_under_10ms() -> None:
    """Median of 5 runs must beat the 10 ms budget (generous margin kept)."""
    # covers: R48
    formula = "1" + " + 1" * 250  # 1001 characters, evaluates to 251.0
    expression_parser.calculate(formula)  # warm-up run excluded from timing
    timings: list[float] = []
    for _ in range(5):
        start = time.perf_counter()
        result = expression_parser.calculate(formula)
        timings.append(time.perf_counter() - start)
        assert result == 251.0
    median = sorted(timings)[2]
    assert median < 0.010, f"median {median * 1000:.2f} ms exceeds the 10 ms budget"


def test_nesting_at_limit_100_is_handled() -> None:
    """100 bracket levels are inside the documented limit — must succeed."""
    # covers: R47
    formula = "(" * 100 + "7" + ")" * 100
    assert expression_parser.calculate(formula) == 7.0


def test_nesting_beyond_limit_never_stack_overflows() -> None:
    """150 levels: typed 'too complex' rejection acceptable; RecursionError
    (an interpreter crash) is NEVER acceptable (SPEC 6, ADR-002 probe)."""
    # covers: R47
    formula = "(" * 150 + "7" + ")" * 150
    try:
        expression_parser.calculate(formula)
    except ExpressionError:
        pass  # typed rejection — the D14-mandated outcome beyond the limit
    # Reaching here without RecursionError IS the invariant under test.


def test_input_at_10000_char_limit_is_handled() -> None:
    """9 997 characters is within the 10 000 limit — must evaluate."""
    # covers: R46
    formula = "1" + " + 1" * 2499
    assert expression_parser.calculate(formula) == 2500.0
