"""Immutable AST node types (D10).

Expression is a closed union; slice-02 widens it with BinaryOp, and later
slices add UnaryNegation / FunctionCall. The operator alphabet is a
Literal type so an illegal operator is unrepresentable (mypy --strict
proves evaluator exhaustiveness over it).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

type BinaryOperator = Literal["+", "-", "*", "/"]


@dataclass(frozen=True, slots=True)
class NumberLiteral:
    """A numeric literal, already converted to an IEEE-754 double."""

    value: float


@dataclass(frozen=True, slots=True)
class BinaryOp:
    """A binary arithmetic operation: left <op> right (SPEC 2.2)."""

    op: BinaryOperator
    left: Expression
    right: Expression


type Expression = NumberLiteral | BinaryOp
