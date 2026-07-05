"""Slice-01 walking-skeleton step definitions (pytest-bdd).

Driving-port-only: every step invokes the public API `expression_parser`
(calculate / parse / evaluate) in-process. No production internals imported.
Error binding per ADR-004: SPEC "SyntaxError" == ExpressionSyntaxError
(0-based .position).
"""

from __future__ import annotations

import pytest
from pytest_bdd import parsers, scenarios, then, when

import expression_parser
from expression_parser import ExpressionError, ExpressionSyntaxError

scenarios("../walking-skeleton.feature")


@when(parsers.parse('the developer calculates the formula "{formula}"'))
def calculate_formula(outcome: dict, formula: str) -> None:
    # covers: R1 R25 R28 R31
    try:
        outcome["result"] = expression_parser.calculate(formula)
    except ExpressionError as error:
        outcome["error"] = error


@when("the developer calculates an empty formula")
def calculate_empty_formula(outcome: dict) -> None:
    # covers: R27
    try:
        outcome["result"] = expression_parser.calculate("")
    except ExpressionError as error:
        outcome["error"] = error


@when(parsers.parse('the developer parses the formula "{formula}" and then evaluates it'))
def parse_then_evaluate(outcome: dict, formula: str) -> None:
    # covers: R52 — parse and evaluate usable as separate steps
    expr = expression_parser.parse(formula)
    outcome["result"] = expression_parser.evaluate(expr)


@then(parsers.parse("the result is exactly {expected:g}"))
def result_is_exactly(outcome: dict, expected: float) -> None:
    # covers: R1 R25 R52 — exact double via the public API, never an error
    assert "error" not in outcome, (
        f"formula was unexpectedly rejected: {outcome.get('error')!r}"
    )
    result = outcome["result"]
    assert isinstance(result, float), f"expected a double, got {type(result).__name__}"
    assert result == expected


@then(parsers.parse("the formula is rejected as invalid at position {position:d}"))
def rejected_as_invalid_at(outcome: dict, position: int) -> None:
    # covers: R27 R28 R31 — typed syntax error with 0-based position
    error = outcome.get("error")
    assert error is not None, (
        f"formula was accepted (result={outcome.get('result')!r}) "
        "but should have been rejected"
    )
    assert isinstance(error, ExpressionSyntaxError), (
        f"expected ExpressionSyntaxError, got {type(error).__name__}: {error}"
    )
    assert error.position == position, (
        f"expected position {position}, got {error.position}"
    )
