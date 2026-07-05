"""Public facade composing the pipeline: parse then evaluate (D8)."""

from __future__ import annotations

from expression_parser.evaluator import evaluate
from expression_parser.parser import parse


def calculate(source: str) -> float:
    """Parse and evaluate a formula string in one call."""
    return evaluate(parse(source))
