"""Evaluator: post-order walk of the Expression AST (SPEC 4).

Dispatch via match + assert_never so mypy proves exhaustiveness over the
closed Expression union (D10).
"""

from __future__ import annotations

from typing import assert_never

from expression_parser.ast_nodes import Expression, NumberLiteral


def evaluate(expr: Expression) -> float:
    """Evaluate a parsed Expression to an IEEE-754 double."""
    match expr:
        case NumberLiteral(value=value):
            return value
        case _:
            assert_never(expr)
