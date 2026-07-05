"""Recursive-descent parser: source -> immutable Expression AST (D18).

One function per grammar production, index-threading instead of shared
cursor state -- each helper takes (tokens, index, depth) and returns
(node, next_index). Slice-06 grammar (SPEC 3):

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

Stack safety is owned, never delegated (D14, ADR-002): input longer
than MAX_SOURCE_LENGTH is rejected before lexing, and EVERY grammar
recursion -- bracket grouping, function arguments, unary-minus chains,
and right-associative exponent towers -- threads the same depth budget:
deeper than MAX_NESTING_DEPTH is rejected as "expression too complex".
Both limits inclusive, both typed errors, never sys.setrecursionlimit.
Flat additive/multiplicative chains cost no recursion (iterative
folds), so all remaining recursion is guarded (~6 frames per level x
100 levels, well inside the interpreter's default budget).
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

MAX_SOURCE_LENGTH: Final[int] = 10_000
MAX_NESTING_DEPTH: Final[int] = 100

_TOO_COMPLEX: Final[str] = "expression too complex"

_ADDITIVE_OPERATORS: Final[Mapping[str, BinaryOperator]] = {"+": "+", "-": "-"}
_MULTIPLICATIVE_OPERATORS: Final[Mapping[str, BinaryOperator]] = {"*": "*", "/": "/"}
_POWER_OPERATORS: Final[Mapping[str, BinaryOperator]] = {"^": "^"}

_OperandParser = Callable[[Sequence[Token], int, int], tuple[Expression, int]]


def parse(source: str) -> Expression:
    """Parse a formula string into an Expression.

    Raises ExpressionSyntaxError (0-based position) on empty input,
    unrecognised characters, a missing operand, leftover tokens after a
    complete expression, or input beyond the D14 complexity limits.
    """
    if len(source) > MAX_SOURCE_LENGTH:
        raise ExpressionSyntaxError(_TOO_COMPLEX, MAX_SOURCE_LENGTH)
    tokens = tokenize(source)
    if not tokens:
        raise ExpressionSyntaxError("empty expression", 0)
    expression, next_index = _parse_expression(tokens, 0, 0)
    if next_index < len(tokens):
        raise ExpressionSyntaxError(
            "unexpected input after expression", tokens[next_index].position
        )
    return expression


def _parse_expression(
    tokens: Sequence[Token], index: int, depth: int
) -> tuple[Expression, int]:
    """expression = term { ("+" | "-") term } (SPEC 3)."""
    return _parse_left_associative(
        tokens, index, depth, _ADDITIVE_OPERATORS, _parse_term
    )


def _parse_term(
    tokens: Sequence[Token], index: int, depth: int
) -> tuple[Expression, int]:
    """term = unary { ("*" | "/") unary } (SPEC 3)."""
    return _parse_left_associative(
        tokens, index, depth, _MULTIPLICATIVE_OPERATORS, _parse_unary
    )


def _parse_left_associative(
    tokens: Sequence[Token],
    index: int,
    depth: int,
    operators: Mapping[str, BinaryOperator],
    parse_operand: _OperandParser,
) -> tuple[Expression, int]:
    """operand { operator-in-table operand }, folded into a left-leaning tree.

    Each loop turn folds the next operand into the accumulated left node,
    which is exactly left-associativity (SPEC 3).
    """
    left, index = parse_operand(tokens, index, depth)
    while (operator := _operator_at(tokens, index, operators)) is not None:
        right, index = parse_operand(tokens, index + 1, depth)
        left = BinaryOp(operator, left, right)
    return left, index


def _parse_unary(
    tokens: Sequence[Token], index: int, depth: int
) -> tuple[Expression, int]:
    """unary = "-" unary | power (SPEC 3).

    Each chained minus is one guarded nesting level (D14): a minus chain
    longer than MAX_NESTING_DEPTH is too complex, never a stack overflow.
    """
    if _is_unary_minus(tokens, index):
        deeper = _deeper(depth, tokens[index].position)
        operand, index = _parse_unary(tokens, index + 1, deeper)
        return UnaryNegation(operand), index
    return _parse_power(tokens, index, depth)


def _parse_power(
    tokens: Sequence[Token], index: int, depth: int
) -> tuple[Expression, int]:
    """power = primary [ "^" unary ] (SPEC 3).

    The base is a primary, never a bare negation, so -2 ^ 2 negates the
    power (R39). The exponent recurses into unary, which yields both
    right-associativity (2 ^ 3 ^ 2 == 2 ^ (3 ^ 2), R41) and a signed
    exponent (2 ^ -3, R40). Each "^" is one guarded nesting level (D14):
    a power tower taller than MAX_NESTING_DEPTH is too complex, never a
    stack overflow.
    """
    base, index = _parse_primary(tokens, index, depth)
    if (operator := _operator_at(tokens, index, _POWER_OPERATORS)) is None:
        return base, index
    deeper = _deeper(depth, tokens[index].position)
    exponent, index = _parse_unary(tokens, index + 1, deeper)
    return BinaryOp(operator, base, exponent), index


def _parse_primary(
    tokens: Sequence[Token], index: int, depth: int
) -> tuple[Expression, int]:
    """primary = number | function-call | "(" expression ")" (SPEC 3)."""
    if index < len(tokens) and tokens[index].type is TokenType.FUNCTION:
        return _parse_function_call(tokens, index, depth)
    if index < len(tokens) and tokens[index].type is TokenType.LPAREN:
        return _parse_bracketed(tokens, index, depth)
    number = _expect(tokens, index, TokenType.NUMBER, "expected a number")
    return NumberLiteral(float(number.lexeme)), index + 1


def _parse_function_call(
    tokens: Sequence[Token], index: int, depth: int
) -> tuple[Expression, int]:
    """The function-name "(" expression ")" alternative -- ``index`` is at the name.

    Name-agnostic (D13): the lexeme is normalised to its canonical
    UPPERCASE registry key, never inspected -- the lexer has already
    validated it against the FUNCTIONS registry.
    """
    canonical_name = tokens[index].lexeme.upper()
    opening = _expect(
        tokens, index + 1, TokenType.LPAREN, "expected '(' after function name"
    )
    argument, index = _parse_expression(
        tokens, index + 2, _deeper(depth, opening.position)
    )
    _expect(tokens, index, TokenType.RPAREN, "expected ')'")
    return FunctionCall(canonical_name, argument), index + 1


def _parse_bracketed(
    tokens: Sequence[Token], index: int, depth: int
) -> tuple[Expression, int]:
    """The "(" expression ")" alternative -- ``index`` is at the "("."""
    inner, index = _parse_expression(
        tokens, index + 1, _deeper(depth, tokens[index].position)
    )
    _expect(tokens, index, TokenType.RPAREN, "expected ')'")
    return inner, index + 1


def _deeper(depth: int, position: int) -> int:
    """depth + 1 under the D14 nesting guard.

    The single depth account for every grammar recursion: brackets,
    function arguments, unary-minus chains, and exponent towers. Level
    MAX_NESTING_DEPTH is handled (inclusive); opening one more is
    rejected as too complex at the opening token's own position.
    """
    if depth == MAX_NESTING_DEPTH:
        raise ExpressionSyntaxError(_TOO_COMPLEX, position)
    return depth + 1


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
