"""Unit pin for token-level trailing garbage (SPEC 4.2, R31).

The slice-01 AT covers character-level garbage ("42 abc"), which the
lexer rejects; a leftover recognised token ("1 2") is rejected by the
parser's own leftover check. This inner-loop test keeps that contract
branch test-backed. Drives the public API only.
"""

from __future__ import annotations

import pytest

import expression_parser
from expression_parser import ExpressionSyntaxError


@pytest.mark.unit
def test_leftover_number_token_after_complete_formula_is_rejected_at_its_position() -> (
    None
):
    # covers: R31 — trailing garbage made of valid tokens is still a syntax error
    with pytest.raises(ExpressionSyntaxError) as excinfo:
        expression_parser.calculate("1 2")
    assert excinfo.value.position == 2
