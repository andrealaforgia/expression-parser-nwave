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
    NumberLiteral,
    UnaryNegation,
)
from expression_parser.errors import DivisionByZeroError, ExpressionOverflowError


def evaluate(expr: Expression) -> float:
    """Evaluate a parsed Expression to an IEEE-754 double."""
    match expr:
        case NumberLiteral(value=value):
            return value
        case UnaryNegation(operand=operand):
            return _require_finite(-evaluate(operand))
        case BinaryOp(op=operator, left=left, right=right):
            return _apply_operator(operator, evaluate(left), evaluate(right))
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
        case _:
            assert_never(operator)
    return _require_finite(result)


def _require_finite(result: float) -> float:
    """D15 overflow policy: every evaluation step must stay finite."""
    if not math.isfinite(result):
        raise ExpressionOverflowError("result is not a finite number")
    return result
