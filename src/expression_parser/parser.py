"""Recursive-descent parser: source -> immutable Expression AST (D18).

One function per grammar production, index-threading instead of shared
cursor state -- each helper takes (tokens, index) and returns
(node, next_index). Slice-02 grammar (SPEC 3):

    expression = term , { ("+" | "-") , term } ;
    term       = primary , { ("*" | "/") , primary } ;
    primary    = number ;

Left-associativity falls out of the iteration: each loop turn folds the
next operand into the accumulated left node. The unary/power levels
between term and primary arrive in slices 03/04.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Final

from expression_parser.ast_nodes import (
    BinaryOp,
    BinaryOperator,
    Expression,
    NumberLiteral,
)
from expression_parser.errors import ExpressionSyntaxError
from expression_parser.lexer import tokenize
from expression_parser.tokens import Token, TokenType

_ADDITIVE_OPERATORS: Final[Mapping[str, BinaryOperator]] = {"+": "+", "-": "-"}
_MULTIPLICATIVE_OPERATORS: Final[Mapping[str, BinaryOperator]] = {"*": "*", "/": "/"}


def parse(source: str) -> Expression:
    """Parse a formula string into an Expression.

    Raises ExpressionSyntaxError (0-based position) on empty input,
    unrecognised characters, a missing operand, or leftover tokens after
    a complete expression.
    """
    tokens = tokenize(source)
    if not tokens:
        raise ExpressionSyntaxError("empty expression", 0)
    expression, next_index = _parse_expression(tokens, 0)
    if next_index < len(tokens):
        raise ExpressionSyntaxError(
            "unexpected input after expression", tokens[next_index].position
        )
    return expression


def _parse_expression(tokens: Sequence[Token], index: int) -> tuple[Expression, int]:
    """expression = term { ("+" | "-") term } (SPEC 3)."""
    left, index = _parse_term(tokens, index)
    while (operator := _operator_at(tokens, index, _ADDITIVE_OPERATORS)) is not None:
        right, index = _parse_term(tokens, index + 1)
        left = BinaryOp(operator, left, right)
    return left, index


def _parse_term(tokens: Sequence[Token], index: int) -> tuple[Expression, int]:
    """term = primary { ("*" | "/") primary } (SPEC 3; unary in slice-03)."""
    left, index = _parse_primary(tokens, index)
    while (
        operator := _operator_at(tokens, index, _MULTIPLICATIVE_OPERATORS)
    ) is not None:
        right, index = _parse_primary(tokens, index + 1)
        left = BinaryOp(operator, left, right)
    return left, index


def _parse_primary(tokens: Sequence[Token], index: int) -> tuple[Expression, int]:
    """primary = number (SPEC 3; the production widens in slice-03/05)."""
    if index == len(tokens):
        raise ExpressionSyntaxError("expected a number", _end_position(tokens))
    token = tokens[index]
    if token.type is not TokenType.NUMBER:
        raise ExpressionSyntaxError("expected a number", token.position)
    return NumberLiteral(float(token.lexeme)), index + 1


def _operator_at(
    tokens: Sequence[Token], index: int, operators: Mapping[str, BinaryOperator]
) -> BinaryOperator | None:
    """The operator at ``index`` if it belongs to ``operators``, else None."""
    if index == len(tokens):
        return None
    token = tokens[index]
    if token.type is not TokenType.OPERATOR:
        return None
    return operators.get(token.lexeme)


def _end_position(tokens: Sequence[Token]) -> int:
    """Position just past the last token -- where a missing operand belongs."""
    last = tokens[-1]
    return last.position + len(last.lexeme)
