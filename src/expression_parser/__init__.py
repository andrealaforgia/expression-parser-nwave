"""expression_parser public API.

RED scaffold authored by DISTILL (slice-01): the API SIGNATURES and the error
taxonomy are contract; the bodies are unimplemented so acceptance tests run
and fail for the right reason. DELIVER replaces the stub bodies with the real
lexer -> parser -> evaluator pipeline (D8 module layout) and removes the
__SCAFFOLD__ marker.
"""

from __future__ import annotations

from typing import Any

from expression_parser.errors import (
    DivisionByZeroError,
    DomainError,
    ExpressionError,
    ExpressionOverflowError,
    ExpressionSyntaxError,
)

__SCAFFOLD__ = True

# Placeholder for the frozen AST union (D10); DELIVER defines it in ast_nodes.py.
Expression = Any

__all__ = [
    "DivisionByZeroError",
    "DomainError",
    "Expression",
    "ExpressionError",
    "ExpressionOverflowError",
    "ExpressionSyntaxError",
    "calculate",
    "evaluate",
    "parse",
    "to_source",
]


def parse(source: str) -> Expression:
    """Parse a formula string into an immutable Expression AST.

    Raises ExpressionSyntaxError with a 0-based position on invalid input.
    """
    raise NotImplementedError("__SCAFFOLD__ slice-01")


def evaluate(expr: Expression) -> float:
    """Evaluate a parsed Expression to an IEEE-754 double."""
    raise NotImplementedError("__SCAFFOLD__ slice-01")


def calculate(source: str) -> float:
    """Convenience facade: parse + evaluate. Total over str — returns a finite
    float or raises a typed ExpressionError (D15)."""
    raise NotImplementedError("__SCAFFOLD__ slice-01")


def to_source(expr: Expression) -> str:
    """Render an Expression back to source text (round-trip enabler, D16)."""
    raise NotImplementedError("__SCAFFOLD__ slice-01")
