# Expectation Charter: a-developer-groups-with-brackets-and-negates-values

## Intent

An application developer overrides precedence with brackets and negates values (including double negation), and every malformed bracket or unsupported unary plus is refused with a positioned SyntaxError. (Slice 03.)

## Preconditions & start recipe

- Library importable in a scratch script or REPL.
- Recipe: `calculate("(1 + 2) * 3")`, `calculate("-3")`, `calculate("--3")`, `calculate("-(2 + 1)")`, `calculate("1 / (2 - 2)")`, `calculate("+3")`, `calculate("()")`, `calculate("(1")`.

## Charter (what to explore)

Explore bracket grouping against precedence (same tokens, different bracketing, different result); nesting several levels deep; negation of literals, bracketed expressions, and repeated negation; every bracket malformation (unbalanced open, stray close, empty pair).

## Expected observations (oracle)

**Positive:**
- `calculate("(1 + 2) * 3")` → exactly `9.0` vs `calculate("1 + 2 * 3")` → `7.0` (SPEC §4.3).
- `calculate("-3")` → `-3.0`; `calculate("--3")` → `3.0` (SPEC §2.3).
- `calculate("-(2 + 1)")` → `-3.0`.
- `calculate("((((5))))")` → `5.0` (arbitrary nesting).
- `calculate("(1")` and `calculate("1)")` → `SyntaxError` with correct position.

**Negative (must NOT happen):**
- `calculate("1 / (2 - 2)")` must NOT return `Infinity` or any number — computed zero divisor must raise `DivisionByZero` (SPEC §4.2).
- `calculate("+3")` must NOT return `3.0` — unary plus is a `SyntaxError` (SPEC §2.3).
- `calculate("()")` must NOT return 0 or be treated as empty — `SyntaxError` (SPEC §2.4).

## Session log (append-only)
