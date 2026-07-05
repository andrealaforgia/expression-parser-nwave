"""Unit pin for a mismatched token where ')' must stand (SPEC 3, R16).

The slice-03 ATs cover a bracket left open at end of input ("(1" -> 2)
and a stray closing bracket ("(1 + 2) + 3)" -> 11); a recognised token
standing where the ')' belongs ("(1 2)") is AT-unreachable and rejected
by the parser's own expect-')' check. This inner-loop test keeps that
contract branch test-backed. Drives the public API only.
"""

from __future__ import annotations

import pytest

import expression_parser
from expression_parser import ExpressionSyntaxError


@pytest.mark.unit
def test_token_in_place_of_closing_bracket_is_rejected_at_that_token() -> None:
    # covers: R16 — the offending token's own 0-based offset is reported
    with pytest.raises(ExpressionSyntaxError) as excinfo:
        expression_parser.calculate("(1 2)")
    assert excinfo.value.position == 3
