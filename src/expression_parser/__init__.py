"""expression_parser public API.

Pure, stateless formula evaluation (SPEC 5.2): parse / evaluate /
calculate. Every failure is a typed ExpressionError (ADR-004); syntax
errors carry a 0-based character position.
"""

from __future__ import annotations

from expression_parser.api import calculate
from expression_parser.ast_nodes import Expression
from expression_parser.errors import (
    DivisionByZeroError,
    DomainError,
    ExpressionError,
    ExpressionOverflowError,
    ExpressionSyntaxError,
)
from expression_parser.evaluator import evaluate
from expression_parser.parser import parse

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


def to_source(expr: Expression) -> str:
    """Render an Expression back to source text (D16).

    Stub until slice-06 (round-trip property); no slice-01 AT touches it.
    """
    raise NotImplementedError("to_source is implemented in slice-06")
