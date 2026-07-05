"""Printer: Expression AST -> canonical source text (D16).

Canonical form (DESIGN Open Question 3, pinned by the slice-06 round-trip
property): NumberLiteral -> str(value); FunctionCall -> NAME(inner) with
the canonical UPPERCASE name; UnaryNegation -> (-inner); BinaryOp ->
(left op right), fully bracketed with one space around the operator.
Fully-bracketed rendering is unambiguous by construction, so
parse(to_source(expr)) == expr holds exactly (frozen-dataclass equality),
including the base-of-power trap: BinaryOp("^", UnaryNegation(x), y)
renders as "((-x) ^ y)", never "-x ^ y".

The walk is iterative (explicit work stack, no call-stack recursion) for
the same D14 stack-safety reasoning as the evaluator: a maximally deep
parse-produced tree renders without approaching the interpreter
recursion limit.
"""

from __future__ import annotations

from typing import assert_never

from expression_parser.ast_nodes import (
    BinaryOp,
    Expression,
    FunctionCall,
    NumberLiteral,
    UnaryNegation,
)


def to_source(expr: Expression) -> str:
    """Render an Expression to source text that re-parses to an equal AST."""
    fragments: list[str] = []
    pending: list[tuple[Expression, bool]] = [(expr, False)]
    while pending:
        node, children_rendered = pending.pop()
        if children_rendered:
            fragments.append(_render(node, fragments))
            continue
        pending.append((node, True))
        pending.extend((child, False) for child in _children_newest_first(node))
    return fragments[0]


def _render(node: Expression, fragments: list[str]) -> str:
    """Render one node whose children's fragments sit on top of ``fragments``."""
    match node:
        case NumberLiteral(value=value):
            return str(value)
        case UnaryNegation():
            return f"(-{fragments.pop()})"
        case BinaryOp(op=operator):
            right = fragments.pop()
            left = fragments.pop()
            return f"({left} {operator} {right})"
        case FunctionCall(name=name):
            return f"{name}({fragments.pop()})"
        case _:
            assert_never(node)


def _children_newest_first(node: Expression) -> tuple[Expression, ...]:
    """Children ordered so the LIFO work stack renders left before right."""
    match node:
        case NumberLiteral():
            return ()
        case UnaryNegation(operand=operand):
            return (operand,)
        case BinaryOp(left=left, right=right):
            return (right, left)
        case FunctionCall(argument=argument):
            return (argument,)
        case _:
            assert_never(node)
