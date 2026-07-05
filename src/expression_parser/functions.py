"""Function registry: the ONLY place a maths function is named (D13, ADR-003).

Adding a one-argument function is one FUNCTIONS entry — the lexer
validates names against the keys, the evaluator applies domain_check then
implementation, and the parser stays name-agnostic (SPEC 5.3, KPI 5).
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Final


@dataclass(frozen=True, slots=True)
class FunctionSpec:
    """One registry row: canonical name, implementation, domain check.

    domain_check returns a rejection message for an argument outside the
    function's mathematical domain, or None when the argument is fine.
    Arity is implicitly 1 by signature (ADR-003).
    """

    canonical_name: str
    implementation: Callable[[float], float]
    domain_check: Callable[[float], str | None]


def _reject_negative_argument(argument: float) -> str | None:
    """SQRT domain: a negative argument is mathematically undefined."""
    if argument < 0:
        return "square root of a negative number is undefined"
    return None


def _unrestricted(argument: float) -> str | None:
    """Domain check for functions defined over every double."""
    return None


def _ceiling_as_double(argument: float) -> float:
    """math.ceil rounding toward +infinity, returned as a double (SPEC 2.6)."""
    return float(math.ceil(argument))


def _floor_as_double(argument: float) -> float:
    """math.floor rounding toward -infinity, returned as a double (SPEC 2.6)."""
    return float(math.floor(argument))


FUNCTIONS: Final[Mapping[str, FunctionSpec]] = {
    "SQRT": FunctionSpec("SQRT", math.sqrt, _reject_negative_argument),
    "ABS": FunctionSpec("ABS", math.fabs, _unrestricted),
    "CEIL": FunctionSpec("CEIL", _ceiling_as_double, _unrestricted),
    "FLOOR": FunctionSpec("FLOOR", _floor_as_double, _unrestricted),
    "ROUND": FunctionSpec("ROUND", lambda value: float(round(value)), _unrestricted),
}
