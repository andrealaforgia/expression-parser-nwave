"""Shared fixtures for expression-parser acceptance steps.

Hexagonal boundary: steps drive ONLY the public API (expression_parser.*).
No internals (lexer/parser/evaluator modules) are ever imported here.
"""

from __future__ import annotations

import pytest


@pytest.fixture
def outcome() -> dict[str, object]:
    """Carries the observable outcome (result or typed error) between steps."""
    return {}
