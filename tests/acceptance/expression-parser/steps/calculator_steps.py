"""Acceptance step definitions for expression-parser (pytest-bdd).

Binds all per-slice .feature files (per-slice JIT: a slice's file is added
here when its slice enters). Driving-port-only: every step invokes the
public API `expression_parser` (calculate / parse / evaluate) in-process.
No production internals imported. Error binding per ADR-004:
SPEC "SyntaxError" == ExpressionSyntaxError (0-based .position),
SPEC "DivisionByZero" == DivisionByZeroError,
SPEC "DomainError" == DomainError,
SPEC "OverflowError" == ExpressionOverflowError.
"""

from __future__ import annotations

from pytest_bdd import parsers, scenarios, then, when

import expression_parser
from expression_parser import (
    DivisionByZeroError,
    DomainError,
    ExpressionError,
    ExpressionOverflowError,
    ExpressionSyntaxError,
)

scenarios(
    "../walking-skeleton.feature",
    "../milestone-2-arithmetic.feature",
    "../milestone-3-brackets-negation.feature",
    "../milestone-4-powers.feature",
    "../milestone-5-functions.feature",
)


@when(parsers.parse('the developer calculates the formula "{formula}"'))
def calculate_formula(outcome: dict[str, object], formula: str) -> None:
    # covers: R1 R2 R5 R6 R7 R8 R9 R10 R11 R12 R13 R14 R15 R16 R17 R18 R19
    # covers: R20 R21 R22 R24 R25 R26 R28 R29 R30 R31 R32 R33 R34 R35 R37
    # covers: R38 R39 R40 R41 R42 R43 R44 R45
    try:
        outcome["result"] = expression_parser.calculate(formula)
    except ExpressionError as error:
        outcome["error"] = error


@when("the developer calculates an empty formula")
def calculate_empty_formula(outcome: dict[str, object]) -> None:
    # covers: R27
    try:
        outcome["result"] = expression_parser.calculate("")
    except ExpressionError as error:
        outcome["error"] = error


@when(
    parsers.parse('the developer parses the formula "{formula}" and then evaluates it')
)
def parse_then_evaluate(outcome: dict[str, object], formula: str) -> None:
    # covers: R52 — parse and evaluate usable as separate steps
    expr = expression_parser.parse(formula)
    outcome["result"] = expression_parser.evaluate(expr)


@then(parsers.parse("the result is exactly {expected:g}"))
def result_is_exactly(outcome: dict[str, object], expected: float) -> None:
    # covers: R1 R25 R52 — exact double via the public API, never an error
    assert "error" not in outcome, (
        f"formula was unexpectedly rejected: {outcome.get('error')!r}"
    )
    result = outcome["result"]
    assert isinstance(result, float), f"expected a double, got {type(result).__name__}"
    assert result == expected


@then(parsers.parse("the formula is rejected as invalid at position {position:d}"))
def rejected_as_invalid_at(outcome: dict[str, object], position: int) -> None:
    # covers: R13 R16 R17 R24 R26 R27 R28 R29 R30 R31 — typed syntax error, 0-based position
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
def rejected_division_by_zero(outcome: dict[str, object]) -> None:
    # covers: R32 — typed DivisionByZeroError, never infinity or NaN
    error = outcome.get("error")
    assert error is not None, (
        f"formula was accepted (result={outcome.get('result')!r}) "
        "but should have been rejected as a division by zero"
    )
    assert isinstance(error, DivisionByZeroError), (
        f"expected DivisionByZeroError, got {type(error).__name__}: {error}"
    )


@then("the formula is rejected because the result is too large")
def rejected_overflow(outcome: dict[str, object]) -> None:
    # covers: R34 — typed ExpressionOverflowError, never inf (D15 isfinite check)
    error = outcome.get("error")
    assert error is not None, (
        f"formula was accepted (result={outcome.get('result')!r}) "
        "but should have been rejected as too large"
    )
    assert isinstance(error, ExpressionOverflowError), (
        f"expected ExpressionOverflowError, got {type(error).__name__}: {error}"
    )


@then("the formula is rejected as mathematically undefined")
def rejected_domain_error(outcome: dict[str, object]) -> None:
    # covers: R33 R34 — DomainError (SQRT of a negative; and the DESIGN Open
    # Question 1 pin: 0 ^ -1 -> math.pow ValueError -> DomainError per D15)
    error = outcome.get("error")
    assert error is not None, (
        f"formula was accepted (result={outcome.get('result')!r}) "
        "but should have been rejected as mathematically undefined"
    )
    assert isinstance(error, DomainError), (
        f"expected DomainError, got {type(error).__name__}: {error}"
    )
