"""Immutable AST node types (D10).

Expression is a closed union over NumberLiteral, UnaryNegation, BinaryOp
and FunctionCall. The operator alphabet is a Literal type so an illegal
operator is unrepresentable (mypy --strict proves evaluator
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


@dataclass(frozen=True, slots=True)
class FunctionCall:
    """A one-argument function application: NAME(argument) (SPEC 2.5).

    name is the canonical UPPERCASE registry key (D13); the lexer has
    already validated it against the FUNCTIONS registry.
    """

    name: str
    argument: Expression


type Expression = NumberLiteral | UnaryNegation | BinaryOp | FunctionCall
