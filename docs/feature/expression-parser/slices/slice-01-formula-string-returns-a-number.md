# Slice 01: Formula string returns a number (@walking-skeleton)

## Goal

`calculate("42")` returns `42.0` through the full lexer → parser → evaluator pipeline; empty or unrecognisable input raises `SyntaxError` carrying a message and a 0-based character position.

## Learning hypothesis

The three-stage pipeline (string → tokens → AST → number), the typed-error channel, and the public API shape (`parse`, `evaluate`, `calculate`) can be proven end-to-end with the thinnest possible language: a single non-negative integer literal.

## Scope

**In:**
- Public API: `parse(source) -> Expression`, `evaluate(expr) -> float`, `calculate(source) -> float`.
- Lexer: NUMBER token (integer digits only in this slice) with source position; rejects unknown characters with `SyntaxError` + position.
- Parser: `NumberLiteral` AST node; rejects empty input and trailing garbage (`42 abc`) with `SyntaxError` + position.
- Evaluator: `NumberLiteral` → IEEE-754 double.
- Surrounding whitespace tolerated (`"  42  "` → 42.0).

**Out:** all operators, brackets, negation, functions, decimal/leading-dot literals (slice-06), any error class other than `SyntaxError`.

## Observable outcome (public API)

| Invocation | Observation |
|---|---|
| `calculate("42")` | `42.0` (a double, not an int type) |
| `calculate("  7 ")` | `7.0` |
| `calculate("")` | `SyntaxError`, position reported |
| `calculate("@")` | `SyntaxError`, position 0 |
| `calculate("42 abc")` | `SyntaxError` at the trailing-garbage position |
| `evaluate(parse("42"))` | `42.0` — parse and evaluate usable as separate steps |
