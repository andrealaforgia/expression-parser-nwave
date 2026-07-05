"""Lexical tokens for the expression language (D8).

Slice-02 vocabulary: number literals and binary operators; later slices
widen TokenType (brackets, functions).
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, unique


@unique
class TokenType(Enum):
    """Kind of lexical token."""

    NUMBER = "NUMBER"
    OPERATOR = "OPERATOR"


@dataclass(frozen=True, slots=True)
class Token:
    """A lexeme with its kind and 0-based source position."""

    type: TokenType
    lexeme: str
    position: int
