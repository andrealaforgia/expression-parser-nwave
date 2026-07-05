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
from expression_parser.printer import to_source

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
