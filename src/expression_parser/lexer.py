"""Lexer: source string -> position-carrying tokens (SPEC 5.1).

Pure function over the input string; the scan cursor is per-call local
state (D11). ASCII digits only -- no locale sensitivity (SPEC 6).
"""

from __future__ import annotations

from expression_parser.errors import ExpressionSyntaxError
from expression_parser.tokens import Token, TokenType

_WHITESPACE = " \t"
_DIGITS = "0123456789"
_OPERATORS = "+-*/^"
_BRACKETS = {"(": TokenType.LPAREN, ")": TokenType.RPAREN}


def tokenize(source: str) -> list[Token]:
    """Convert a formula string into tokens.

    Raises ExpressionSyntaxError with the 0-based position of the first
    unrecognised character.
    """
    tokens: list[Token] = []
    position = 0
    while position < len(source):
        character = source[position]
        if character in _WHITESPACE:
            position += 1
            continue
        if character in _DIGITS:
            number_token = _scan_number(source, position)
            tokens.append(number_token)
            position += len(number_token.lexeme)
            continue
        if character in _OPERATORS:
            tokens.append(Token(TokenType.OPERATOR, character, position))
            position += 1
            continue
        if character in _BRACKETS:
            tokens.append(Token(_BRACKETS[character], character, position))
            position += 1
            continue
        raise ExpressionSyntaxError(f"unrecognised character {character!r}", position)
    return tokens


def _scan_number(source: str, start: int) -> Token:
    """number = digits (SPEC 3; decimals arrive in slice-06)."""
    end = start
    while end < len(source) and source[end] in _DIGITS:
        end += 1
    return Token(TokenType.NUMBER, source[start:end], start)
