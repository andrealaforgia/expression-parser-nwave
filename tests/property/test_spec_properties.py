"""SPEC 7.3 property tests (KPI 3) — DISTILL-owned, slice-06.

Drives ONLY the public API (`expression_parser.calculate` / `parse` /
`evaluate` / `to_source`). `ast_nodes` is imported solely as generator
input for the round-trip property — its types are part of the public
surface (`Expression` union, D10); no internals (lexer/parser modules)
are touched.

to_source canonical form (DESIGN Open Question 3 — PINNED HERE):
- NumberLiteral      -> str(value)              e.g. "42.0", "0.5"
- FunctionCall       -> NAME(inner)             canonical UPPERCASE name
- UnaryNegation      -> (-inner)                bracketed, no space after -
- BinaryOp           -> (left op right)         fully bracketed, one space
                                                around the operator
Fully-bracketed rendering is unambiguous by construction, so
parse(to_source(e)) == e holds EXACTLY (frozen-dataclass equality) —
including the tricky base-of-power case: BinaryOp("^", UnaryNegation(x), y)
renders as "((-x) ^ y)", never "-x ^ y" (which would re-parse as -(x^y)).
"""

from __future__ import annotations

import math

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

import expression_parser
from expression_parser import ExpressionError
from expression_parser.ast_nodes import (
    BinaryOp,
    Expression,
    FunctionCall,
    NumberLiteral,
    UnaryNegation,
)

pytestmark = pytest.mark.unit

_NUMBERS = st.sampled_from([0.0, 0.5, 1.0, 2.0, 2.25, 3.5, 42.0]).map(NumberLiteral)


def _expressions() -> st.SearchStrategy[Expression]:
    return st.recursive(
        _NUMBERS,
        lambda children: st.one_of(
            st.builds(UnaryNegation, children),
            st.builds(
                FunctionCall,
                st.sampled_from(["SQRT", "ABS", "CEIL", "FLOOR"]),
                children,
            ),
            st.builds(
                BinaryOp,
                st.sampled_from(["+", "-", "*", "/", "^"]),
                children,
                children,
            ),
        ),
        max_leaves=8,
    )


@settings(deadline=None)
@given(_expressions())
def test_round_trip_via_to_source(expr: Expression) -> None:
    """SPEC 7.3a: pretty-printing then re-parsing yields an equivalent AST."""
    # covers: R50 — round-trip via the pinned canonical form (module docstring)
    rendered = expression_parser.to_source(expr)
    assert expression_parser.parse(rendered) == expr, (
        f"round-trip broke: {expr!r} rendered as {rendered!r}"
    )


@settings(deadline=None)
@given(
    st.one_of(
        st.text(max_size=60),
        st.text(alphabet="0123456789+-*/^(). SQRTABSCEILFLORsqrt", max_size=60),
    )
)
def test_calculate_is_total_finite_or_typed_error(source: str) -> None:
    """SPEC 7.3b: calculate never returns NaN/Infinity for ANY input string —
    it returns a finite float XOR raises a typed ExpressionError (D15)."""
    # covers: R36
    try:
        result = expression_parser.calculate(source)
    except ExpressionError:
        return  # typed rejection is the other half of the contract
    assert isinstance(result, float)
    assert math.isfinite(result), f"non-finite result {result!r} for {source!r}"
    assert not math.isnan(result)


@settings(deadline=None)
@given(st.integers(-40_000, 40_000).map(lambda n: n / 4))
def test_abs_is_never_negative(value: float) -> None:
    """SPEC 7.3c: ABS(x) >= 0 for all finite results."""
    # covers: R51
    literal = str(abs(value))
    formula = f"ABS(-{literal})" if value < 0 else f"ABS({literal})"
    assert expression_parser.calculate(formula) >= 0.0


@settings(deadline=None)
@given(st.integers(-40_000, 40_000).map(lambda n: n / 4))
def test_floor_le_value_le_ceil(value: float) -> None:
    """SPEC 7.3c: FLOOR(x) <= x <= CEIL(x) for all finite results."""
    # covers: R51
    literal = str(abs(value))
    rendered = f"-{literal}" if value < 0 else literal
    floor = expression_parser.calculate(f"FLOOR({rendered})")
    ceil = expression_parser.calculate(f"CEIL({rendered})")
    assert floor <= value <= ceil
