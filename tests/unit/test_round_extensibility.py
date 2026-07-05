"""KPI-5 extensibility demo (SPEC 5.3, R23): ROUND added as one registry entry.

ROUND was added to the FUNCTIONS registry as exactly ONE dict entry in
functions.py — zero lexer, parser, evaluator, or printer edits. The lexer
validates names against registry keys, the parser is name-agnostic, and
the evaluator applies domain_check then implementation (D13, ADR-003).

Rounding mode: Python's builtin round() — IEEE-754 round-half-to-even
(banker's rounding), so ROUND(2.5) == 2.0 while ROUND(3.5) == 4.0.
Drives the public API only.
"""

from __future__ import annotations

import pytest

import expression_parser


@pytest.mark.unit
def test_round_at_the_midpoint_rounds_half_to_even() -> None:
    # covers: R23 — one registry entry; banker's rounding pinned at .5
    assert expression_parser.calculate("ROUND(2.5)") == 2.0
    assert expression_parser.calculate("ROUND(3.5)") == 4.0


@pytest.mark.unit
def test_round_below_the_midpoint_in_lowercase_rounds_down() -> None:
    # covers: R23 + R30 — case-insensitive lookup reaches the new entry
    assert expression_parser.calculate("round(2.4)") == 2.0
