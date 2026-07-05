"""Evaluator: post-order walk of the Expression AST (SPEC 4).

Dispatch via match + assert_never so mypy proves exhaustiveness over the
closed Expression union and the BinaryOperator alphabet (D10). Overflow
policy per D15: every arithmetic step is checked with math.isfinite;
division by zero is pre-checked before dividing.
"""

from __future__ import annotations

import math
from typing import assert_never

from expression_parser.ast_nodes import (
    BinaryOp,
    BinaryOperator,
    Expression,
    FunctionCall,
    NumberLiteral,
    UnaryNegation,
)
from expression_parser.errors import (
    DivisionByZeroError,
    DomainError,
    ExpressionOverflowError,
)
from expression_parser.functions import FUNCTIONS


def evaluate(expr: Expression) -> float:
    """Evaluate a parsed Expression to an IEEE-754 double."""
    match expr:
        case NumberLiteral(value=value):
            return value
        case UnaryNegation(operand=operand):
            return _require_finite(-evaluate(operand))
        case BinaryOp(op=operator, left=left, right=right):
            return _apply_operator(operator, evaluate(left), evaluate(right))
        case FunctionCall(name=name, argument=argument):
            return _apply_function(name, evaluate(argument))
        case _:
            assert_never(expr)


def _apply_operator(operator: BinaryOperator, left: float, right: float) -> float:
    """Apply one binary operator per SPEC 4 semantics (D15 policy)."""
    match operator:
        case "+":
            result = left + right
        case "-":
            result = left - right
        case "*":
            result = left * right
        case "/":
            if right == 0.0:
                raise DivisionByZeroError("division by zero")
            result = left / right
        case "^":
            result = _raise_to_power(left, right)
        case _:
            assert_never(operator)
    return _require_finite(result)


def _apply_function(name: str, argument: float) -> float:
    """Apply a registry function per ADR-003: domain check, then impl.

    A domain_check rejection message becomes a DomainError; the result
    still passes the D15 isfinite check like every evaluation step.
    """
    spec = FUNCTIONS[name]
    rejection = spec.domain_check(argument)
    if rejection is not None:
        raise DomainError(rejection)
    return _require_finite(spec.implementation(argument))


def _raise_to_power(base: float, exponent: float) -> float:
    """base ^ exponent via math.pow under the D15 translation table.

    ValueError (mathematically undefined, e.g. 0 ^ -1) -> DomainError;
    OverflowError (finite operands, oversized result, e.g. 10 ^ 1000) ->
    ExpressionOverflowError. 0 ^ 0 = 1 (R35) needs no special case:
    math.pow(x, 0.0) returns 1.0 by documented contract -- the AT pins it.
    """
    try:
        return math.pow(base, exponent)
    except ValueError as error:
        raise DomainError("power is mathematically undefined") from error
    except OverflowError as error:
        raise ExpressionOverflowError("result is too large to represent") from error


def _require_finite(result: float) -> float:
    """D15 overflow policy: every evaluation step must stay finite."""
    if not math.isfinite(result):
        raise ExpressionOverflowError("result is not a finite number")
    return result
