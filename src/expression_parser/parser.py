"""Recursive-descent parser: source -> immutable Expression AST (D18).

One function per grammar production, index-threading instead of shared
cursor state -- each helper takes (tokens, index) and returns
(node, next_index). Slice-01 grammar: primary = number.
"""

from __future__ import annotations

from expression_parser.ast_nodes import Expression, NumberLiteral
from expression_parser.errors import ExpressionSyntaxError
from expression_parser.lexer import tokenize
from expression_parser.tokens import Token


def parse(source: str) -> Expression:
    """Parse a formula string into an Expression.

    Raises ExpressionSyntaxError (0-based position) on empty input,
    unrecognised characters, or leftover tokens after a complete
    expression.
    """
    tokens = tokenize(source)
    if not tokens:
        raise ExpressionSyntaxError("empty expression", 0)
    expression, next_index = _parse_primary(tokens, 0)
    if next_index < len(tokens):
        raise ExpressionSyntaxError(
            "unexpected input after expression", tokens[next_index].position
        )
    return expression


def _parse_primary(tokens: list[Token], index: int) -> tuple[Expression, int]:
    """primary = number (SPEC 3; the production widens in slice-03/05)."""
    number_token = tokens[index]
    return NumberLiteral(float(number_token.lexeme)), index + 1
