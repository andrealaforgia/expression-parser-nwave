"""Typed error taxonomy for expression_parser.

CONTRACT, not scaffold: this taxonomy is the DESIGN commitment (D12, ADR-004).
ATs bind to these concrete names. SPEC 4.2 name mapping:

    SyntaxError    -> ExpressionSyntaxError (position: int, 0-based char offset)
    DivisionByZero -> DivisionByZeroError
    DomainError    -> DomainError
    OverflowError  -> ExpressionOverflowError

No builtin shadowing, no builtin subclassing (ADR-004).
"""

from __future__ import annotations


class ExpressionError(Exception):
    """Base class for every error this library raises.

    ``except ExpressionError`` is the total catch for library failures.
    """

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class ExpressionSyntaxError(ExpressionError):
    """Parse-time failure: unrecognised token, unbalanced brackets, dangling
    operator, empty input, unknown function name, trailing garbage, or
    "expression too complex" (length/depth guards, D14).

    Carries the 0-based character offset of the offending token.
    """

    def __init__(self, message: str, position: int) -> None:
        super().__init__(message)
        self.position = position


class DivisionByZeroError(ExpressionError):
    """Right operand of ``/`` evaluated to 0."""


class DomainError(ExpressionError):
    """Mathematically undefined operation: a function argument outside its
    domain (e.g. SQRT(-1)) or an undefined power result (e.g. 0 ^ -1).
    """


class ExpressionOverflowError(ExpressionError):
    """Result of an evaluation step is non-finite (e.g. 10 ^ 1000)."""
