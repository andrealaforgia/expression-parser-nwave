"""Acceptance step definitions for expression-parser (pytest-bdd).

Binds all per-slice .feature files (per-slice JIT: a slice's file is added
here when its slice enters). Driving-port-only: every step invokes the
public API `expression_parser` (calculate / parse / evaluate) in-process.
No production internals imported. Error binding per ADR-004:
SPEC "SyntaxError" == ExpressionSyntaxError (0-based .position),
SPEC "DivisionByZero" == DivisionByZeroError.
"""

from __future__ import annotations

from pytest_bdd import parsers, scenarios, then, when

import expression_parser
from expression_parser import (
    DivisionByZeroError,
    ExpressionError,
    ExpressionSyntaxError,
)

scenarios(
    "../walking-skeleton.feature",
    "../milestone-2-arithmetic.feature",
    "../milestone-3-brackets-negation.feature",
)


@when(parsers.parse('the developer calculates the formula "{formula}"'))
def calculate_formula(outcome: dict, formula: str) -> None:
    # covers: R1 R6 R7 R8 R9 R10 R12 R13 R14 R15 R16 R17 R25 R28 R29 R31 R32 R37 R38 R42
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


@when(
    parsers.parse('the developer parses the formula "{formula}" and then evaluates it')
)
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
    # covers: R13 R16 R17 R27 R28 R29 R31 — typed syntax error with 0-based position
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


@then("the formula is rejected because of a division by zero")
def rejected_division_by_zero(outcome: dict) -> None:
    # covers: R32 — typed DivisionByZeroError, never infinity or NaN
    error = outcome.get("error")
    assert error is not None, (
        f"formula was accepted (result={outcome.get('result')!r}) "
        "but should have been rejected as a division by zero"
    )
    assert isinstance(error, DivisionByZeroError), (
        f"expected DivisionByZeroError, got {type(error).__name__}: {error}"
    )
