"""Unit pins closing real gaps surfaced by mutation testing (KPI 6).

Each test kills one or more mutmut survivors that no AT reached; every
pin asserts the SPEC contract (typed error + 0-based position, or exact
value) through the public API only. Kill map:

    exact-10000 accepted        -> parser.parse (len > MAX -> len >= MAX)
    10001 rejected at 10000     -> parser.parse (guard position -> None)
    ".5" evaluates              -> lexer leading-dot lookahead off-by-one
    "1 + 2 *" rejected at 7     -> parser._end_position (tokens[-1] -> tokens[+1])
    "(" rejected at 1           -> lexer bracket-token lexeme -> None
    SQRT(0) evaluates to 0.0    -> functions SQRT domain (< 0 -> <= 0 / < 1)
    "SQRT" rejected at 4        -> lexer function-token position -> None
    101 minus signs at 100      -> parser depth-guard family: start depth
                                   0 -> 1, depth + 1 -> depth + 2, and the
                                   guard's position argument -> None (the
                                   deselected depth ATs pin only the type
                                   and "too complex" message, not position)
    101 bracket levels at 100   -> parser._parse_bracketed guard position ->
                                   None. Deep-bracket recursion cannot run
                                   under mutmut's trampoline (RecursionError
                                   from instrumentation frames), so this pin
                                   is deselected from mutation runs via the
                                   "nesting_beyond_limit" keyword — it guards
                                   the real suite, not the mutation ledger.
"""

from __future__ import annotations

import pytest

import expression_parser
from expression_parser import ExpressionSyntaxError

pytestmark = pytest.mark.unit


def test_formula_of_exactly_10000_characters_is_accepted() -> None:
    # covers: R46 — MAX_SOURCE_LENGTH is inclusive (boundary pin)
    formula = "1" + " + 1" * 2499 + " " * 3
    assert len(formula) == 10_000
    assert expression_parser.calculate(formula) == 2500.0


def test_formula_of_10001_characters_is_rejected_at_position_10000() -> None:
    # covers: R46 — the length guard reports the limit as its position
    formula = "1" + " + 1" * 2499 + " " * 4
    assert len(formula) == 10_001
    with pytest.raises(ExpressionSyntaxError) as excinfo:
        expression_parser.calculate(formula)
    assert excinfo.value.position == 10_000


def test_leading_dot_literal_at_the_very_end_of_input_evaluates() -> None:
    # covers: R3 — the dot-digit lookahead is exact at end of input
    assert expression_parser.calculate(".5") == 0.5


def test_missing_operand_at_end_is_reported_just_past_the_last_token() -> None:
    # covers: R16 — end-of-input errors point just past the LAST token
    with pytest.raises(ExpressionSyntaxError) as excinfo:
        expression_parser.calculate("1 + 2 *")
    assert excinfo.value.position == 7


def test_lone_opening_bracket_is_rejected_at_position_one() -> None:
    # covers: R16 — missing operand after "(" points just past the bracket
    with pytest.raises(ExpressionSyntaxError) as excinfo:
        expression_parser.calculate("(")
    assert excinfo.value.position == 1


def test_bare_function_name_is_rejected_just_past_the_name() -> None:
    # covers: R16 — a function name with no "(" errors just past the name
    with pytest.raises(ExpressionSyntaxError) as excinfo:
        expression_parser.calculate("SQRT")
    assert excinfo.value.position == 4


def test_square_root_of_zero_is_inside_the_domain() -> None:
    # covers: SPEC 2.6 boundary — zero is NOT negative; SQRT(0) must evaluate
    assert expression_parser.calculate("SQRT(0)") == 0.0


def test_101_minus_signs_are_rejected_at_the_101st_sign() -> None:
    # covers: R47 — the depth guard fires at level 101 exactly and reports
    # the offending token's own position (light recursion: runs instrumented)
    with pytest.raises(ExpressionSyntaxError) as excinfo:
        expression_parser.calculate("-" * 101 + "7")
    assert excinfo.value.position == 100


def test_nesting_beyond_limit_reports_the_position_of_the_101st_bracket() -> None:
    # covers: R47 — bracket-path depth guard reports the opening bracket's
    # own position ("nesting_beyond_limit" in the name deselects this from
    # instrumented mutation runs; see module docstring)
    with pytest.raises(ExpressionSyntaxError) as excinfo:
        expression_parser.calculate("(" * 101 + "7" + ")" * 101)
    assert excinfo.value.position == 100
