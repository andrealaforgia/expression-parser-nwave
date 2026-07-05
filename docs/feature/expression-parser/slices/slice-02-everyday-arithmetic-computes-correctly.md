# Slice 02: Everyday arithmetic computes correctly

## Goal

Developer computes `+ - * /` formulas and gets textbook answers: precedence (`1 + 2 * 3` = 7), left-associativity (`10 - 2 - 3` = 5), real division (`7 / 2` = 3.5). Division by zero raises `DivisionByZero` — never Infinity, never NaN.

## Learning hypothesis

The precedence-climbing grammar shape (SPEC §3: `expression` = additive level, `term` = multiplicative level) is the keystone abstraction — once it holds for two precedence levels with left-associativity, slices 3-5 attach as additional grammar levels without rework.

## Scope

**In:**
- Lexer: OPERATOR tokens `+ - * /` (binary only).
- Parser: `BinaryOp(op, left, right)` AST node; grammar levels `expression`/`term` per SPEC §3; left-associativity for all four operators.
- Evaluator: IEEE-754 addition, subtraction, multiplication, real division.
- `DivisionByZero` when the right operand of `/` evaluates to 0 — including computed zero (`1 / (2 - 2)` once brackets exist; in this slice `1 / 0` and `4 / (0)` equivalents expressible without brackets, e.g. `1 / 0`, `3 / 0 / 2`).
- Dangling-operator `SyntaxError` with position (`2 +`, `* 3`).

**Out:** brackets, unary minus (`-3` is a `SyntaxError` until slice-03), `^`, functions, decimals.

## Observable outcome (public API)

| Invocation | Observation |
|---|---|
| `calculate("1 + 2 * 3")` | `7.0` |
| `calculate("10 - 2 - 3")` | `5.0` |
| `calculate("7 / 2")` | `3.5` |
| `calculate("1 / 0")` | `DivisionByZero` — NOT `inf`, NOT a number |
| `calculate("2 +")` | `SyntaxError` with position of the dangling operator |
