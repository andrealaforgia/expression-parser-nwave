"""Lexical tokens for the expression language (D8).

The full vocabulary: number literals, binary operators, round brackets,
and function names.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, unique


@unique
class TokenType(Enum):
    """Kind of lexical token."""

    NUMBER = "NUMBER"
    OPERATOR = "OPERATOR"
    LPAREN = "LPAREN"
    RPAREN = "RPAREN"
    FUNCTION = "FUNCTION"


@dataclass(frozen=True, slots=True)
class Token:
    """A lexeme with its kind and 0-based source position."""

    type: TokenType
    lexeme: str
    position: int
