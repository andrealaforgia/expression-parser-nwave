"""Immutable AST node types (D10).

Expression is a closed union; slice-03 widens it with UnaryNegation, and
slice-05 adds FunctionCall. The operator alphabet is a Literal type so an
illegal operator is unrepresentable (mypy --strict proves evaluator
exhaustiveness over it).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

type BinaryOperator = Literal["+", "-", "*", "/", "^"]


@dataclass(frozen=True, slots=True)
class NumberLiteral:
    """A numeric literal, already converted to an IEEE-754 double."""

    value: float


@dataclass(frozen=True, slots=True)
class UnaryNegation:
    """Arithmetic negation of a sub-expression: -operand (SPEC 2.3)."""

    operand: Expression


@dataclass(frozen=True, slots=True)
class BinaryOp:
    """A binary arithmetic operation: left <op> right (SPEC 2.2)."""

    op: BinaryOperator
    left: Expression
    right: Expression


type Expression = NumberLiteral | UnaryNegation | BinaryOp
