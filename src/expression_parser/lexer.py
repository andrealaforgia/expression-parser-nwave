"""Lexer: source string -> position-carrying tokens (SPEC 5.1).

Pure function over the input string; the scan cursor is per-call local
state (D11). ASCII digits and letters only -- no locale sensitivity
(SPEC 6). Function names are validated here against the FUNCTIONS
registry so unknown names are rejected with the name's exact start
position (D13, ADR-003).
"""

from __future__ import annotations

from string import ascii_letters

from expression_parser.errors import ExpressionSyntaxError
from expression_parser.functions import FUNCTIONS
from expression_parser.tokens import Token, TokenType

_WHITESPACE = " \t"
_DIGITS = "0123456789"
_LETTERS = ascii_letters
_OPERATORS = "+-*/^"
_BRACKETS = {"(": TokenType.LPAREN, ")": TokenType.RPAREN}


def tokenize(source: str) -> list[Token]:
    """Convert a formula string into tokens.

    Raises ExpressionSyntaxError with the 0-based position of the first
    unrecognised character or unknown function name.
    """
    tokens: list[Token] = []
    position = 0
    while position < len(source):
        character = source[position]
        if character in _WHITESPACE:
            position += 1
            continue
        if character in _DIGITS or _starts_leading_dot_literal(source, position):
            number_token = _scan_number(source, position)
            tokens.append(number_token)
            position += len(number_token.lexeme)
            continue
        if character in _LETTERS:
            function_token = _scan_function_name(source, position)
            tokens.append(function_token)
            position += len(function_token.lexeme)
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


def _starts_leading_dot_literal(source: str, position: int) -> bool:
    """True when a '.' begins a leading-dot literal like '.5' (R3)."""
    return (
        source[position] == "."
        and position + 1 < len(source)
        and source[position + 1] in _DIGITS
    )


def _scan_number(source: str, start: int) -> Token:
    """number = digits [ "." digits ] | "." digits (R2, R3).

    A dot not followed by a digit is never consumed -- it surfaces as an
    unrecognised character at its own position (R4: "1." rejected at the
    dot, "1 . 5" rejected at the stray dot).
    """
    end = _index_past_run(source, start, _DIGITS)
    if end + 1 < len(source) and source[end] == "." and source[end + 1] in _DIGITS:
        end = _index_past_run(source, end + 1, _DIGITS)
    return Token(TokenType.NUMBER, source[start:end], start)


def _scan_function_name(source: str, start: int) -> Token:
    """function name = ASCII letter run, validated against FUNCTIONS (D13).

    Lookup is case-insensitive via ASCII .upper(); the token preserves
    the original lexeme. An unknown name is rejected at the name's start
    position (SPEC 4.2, R30).
    """
    end = _index_past_run(source, start, _LETTERS)
    lexeme = source[start:end]
    if lexeme.upper() not in FUNCTIONS:
        raise ExpressionSyntaxError(f"unknown function {lexeme!r}", start)
    return Token(TokenType.FUNCTION, lexeme, start)


def _index_past_run(source: str, start: int, alphabet: str) -> int:
    """Index just past the run of ``alphabet`` characters beginning at ``start``."""
    end = start
    while end < len(source) and source[end] in alphabet:
        end += 1
    return end
