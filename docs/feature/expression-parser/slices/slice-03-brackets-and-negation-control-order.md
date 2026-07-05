# Slice 03: Brackets and negation control evaluation order

## Goal

Developer overrides precedence with round brackets (`(1 + 2) * 3` = 9, arbitrary nesting) and negates any value with prefix `-` (`-3`, `-(2 + 1)`, `--3` = 3). Unary plus (`+3`), empty brackets (`()`), and unbalanced brackets are `SyntaxError` with position.

## Learning hypothesis

The `unary` and `primary` grammar levels (SPEC §3) complete the recursive-descent skeleton: bracket grouping recurses back into `expression`, and unary minus sits between the multiplicative and power levels — the exact seams slice-04 (power) and slice-05 (function-call argument brackets) plug into.

## Scope

**In:**
- Lexer: LPAREN/RPAREN tokens.
- Parser: `UnaryNegation(operand)` AST node; `primary = "(" expression ")"` grouping with arbitrary nesting; repeated negation (`--3`).
- Unary `-` binds tighter than `*`/`/`, looser than `^` (the `^` interplay lands in slice-04; this slice fixes the AST shape).
- `SyntaxError` + position for: unbalanced `(1`, stray `)`, empty `()`, unary plus `+3`.
- `DivisionByZero` for computed zero divisors now expressible: `1 / (2 - 2)`.

**Out:** `^` operator, functions, decimals, deep-nesting limits (100-level guarantee is slice-06).

## Observable outcome (public API)

| Invocation | Observation |
|---|---|
| `calculate("(1 + 2) * 3")` | `9.0` |
| `calculate("-3")` | `-3.0` |
| `calculate("--3")` | `3.0` |
| `calculate("-(2 + 1)")` | `-3.0` |
| `calculate("1 / (2 - 2)")` | `DivisionByZero` — NOT `inf` |
| `calculate("+3")` | `SyntaxError` (unary plus unsupported), position 0 |
| `calculate("()")` | `SyntaxError` with position |
| `calculate("(1")` | `SyntaxError` (unbalanced bracket) with position |
