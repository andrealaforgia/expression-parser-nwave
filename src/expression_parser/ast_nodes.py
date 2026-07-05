"""Immutable AST node types (D10).

Expression is a closed union; slice-01 starts it narrow (NumberLiteral
only) and later slices widen it with BinaryOp / UnaryNegation /
FunctionCall.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class NumberLiteral:
    """A numeric literal, already converted to an IEEE-754 double."""

    value: float


type Expression = NumberLiteral
