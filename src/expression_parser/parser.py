"""Recursive-descent parser: source -> immutable Expression AST (D18).

One function per grammar production, index-threading instead of shared
cursor state -- each helper takes (tokens, index) and returns
(node, next_index). Slice-05 grammar (SPEC 3):

    expression = term , { ("+" | "-") , term } ;
    term       = unary , { ("*" | "/") , unary } ;
    unary      = "-" , unary | power ;
    power      = primary , [ "^" , unary ] ;
    primary    = number
               | function-name , "(" , expression , ")"
               | "(" , expression , ")" ;

Left-associativity falls out of the iteration: each loop turn folds the
next operand into the accumulated left node. Power is right-associative
because its exponent recurses back into unary (SPEC 2.2/2.3).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from typing import Final

from expression_parser.ast_nodes import (
    BinaryOp,
    BinaryOperator,
    Expression,
    FunctionCall,
    NumberLiteral,
    UnaryNegation,
)
from expression_parser.errors import ExpressionSyntaxError
from expression_parser.lexer import tokenize
from expression_parser.tokens import Token, TokenType

_ADDITIVE_OPERATORS: Final[Mapping[str, BinaryOperator]] = {"+": "+", "-": "-"}
_MULTIPLICATIVE_OPERATORS: Final[Mapping[str, BinaryOperator]] = {"*": "*", "/": "/"}
_POWER_OPERATORS: Final[Mapping[str, BinaryOperator]] = {"^": "^"}

_OperandParser = Callable[[Sequence[Token], int], tuple[Expression, int]]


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
    return _parse_left_associative(tokens, index, _ADDITIVE_OPERATORS, _parse_term)


def _parse_term(tokens: Sequence[Token], index: int) -> tuple[Expression, int]:
    """term = unary { ("*" | "/") unary } (SPEC 3)."""
    return _parse_left_associative(
        tokens, index, _MULTIPLICATIVE_OPERATORS, _parse_unary
    )


def _parse_left_associative(
    tokens: Sequence[Token],
    index: int,
    operators: Mapping[str, BinaryOperator],
    parse_operand: _OperandParser,
) -> tuple[Expression, int]:
    """operand { operator-in-table operand }, folded into a left-leaning tree.

    Each loop turn folds the next operand into the accumulated left node,
    which is exactly left-associativity (SPEC 3).
    """
    left, index = parse_operand(tokens, index)
    while (operator := _operator_at(tokens, index, operators)) is not None:
        right, index = parse_operand(tokens, index + 1)
        left = BinaryOp(operator, left, right)
    return left, index


def _parse_unary(tokens: Sequence[Token], index: int) -> tuple[Expression, int]:
    """unary = "-" unary | power (SPEC 3)."""
    if _is_unary_minus(tokens, index):
        operand, index = _parse_unary(tokens, index + 1)
        return UnaryNegation(operand), index
    return _parse_power(tokens, index)


def _parse_power(tokens: Sequence[Token], index: int) -> tuple[Expression, int]:
    """power = primary [ "^" unary ] (SPEC 3).

    The base is a primary, never a bare negation, so -2 ^ 2 negates the
    power (R39). The exponent recurses into unary, which yields both
    right-associativity (2 ^ 3 ^ 2 == 2 ^ (3 ^ 2), R41) and a signed
    exponent (2 ^ -3, R40).
    """
    base, index = _parse_primary(tokens, index)
    if (operator := _operator_at(tokens, index, _POWER_OPERATORS)) is None:
        return base, index
    exponent, index = _parse_unary(tokens, index + 1)
    return BinaryOp(operator, base, exponent), index


def _parse_primary(tokens: Sequence[Token], index: int) -> tuple[Expression, int]:
    """primary = number | function-call | "(" expression ")" (SPEC 3)."""
    if index < len(tokens) and tokens[index].type is TokenType.FUNCTION:
        return _parse_function_call(tokens, index)
    if index < len(tokens) and tokens[index].type is TokenType.LPAREN:
        return _parse_bracketed(tokens, index)
    number = _expect(tokens, index, TokenType.NUMBER, "expected a number")
    return NumberLiteral(float(number.lexeme)), index + 1


def _parse_function_call(tokens: Sequence[Token], index: int) -> tuple[Expression, int]:
    """The function-name "(" expression ")" alternative -- ``index`` is at the name.

    Name-agnostic (D13): the lexeme is normalised to its canonical
    UPPERCASE registry key, never inspected -- the lexer has already
    validated it against the FUNCTIONS registry.
    """
    canonical_name = tokens[index].lexeme.upper()
    _expect(tokens, index + 1, TokenType.LPAREN, "expected '(' after function name")
    argument, index = _parse_expression(tokens, index + 2)
    _expect(tokens, index, TokenType.RPAREN, "expected ')'")
    return FunctionCall(canonical_name, argument), index + 1


def _parse_bracketed(tokens: Sequence[Token], index: int) -> tuple[Expression, int]:
    """The "(" expression ")" alternative -- ``index`` is at the "("."""
    inner, index = _parse_expression(tokens, index + 1)
    _expect(tokens, index, TokenType.RPAREN, "expected ')'")
    return inner, index + 1


def _expect(
    tokens: Sequence[Token], index: int, token_type: TokenType, message: str
) -> Token:
    """The token at ``index`` if it has ``token_type``, else raise.

    Position policy (R16): past the last token the error points just past
    it (_end_position); otherwise it points at the offending token.
    """
    if index == len(tokens):
        raise ExpressionSyntaxError(message, _end_position(tokens))
    token = tokens[index]
    if token.type is not token_type:
        raise ExpressionSyntaxError(message, token.position)
    return token


def _is_unary_minus(tokens: Sequence[Token], index: int) -> bool:
    """True when the token at ``index`` is a "-" starting a negation."""
    if index == len(tokens):
        return False
    token = tokens[index]
    return token.type is TokenType.OPERATOR and token.lexeme == "-"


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
