# Expectation Charter: a-developer-groups-with-brackets-and-negates-values

## Intent

An application developer overrides precedence with brackets and negates values (including double negation), and every malformed bracket or unsupported unary plus is refused with a positioned typed syntax error. (Slice 03.)

## Preconditions & start recipe

- Library importable in a scratch script or REPL.
- The library's errors are its own `ExpressionError` family by design (ADR-004) — they are NOT Python's builtin `SyntaxError`/`OverflowError`; catch `ExpressionError` for the whole family.
- Recipe: `calculate("(1 + 2) * 3")`, `calculate("-3")`, `calculate("--3")`, `calculate("-(2 + 1)")`, `calculate("1 / (2 - 2)")`, `calculate("+3")`, `calculate("()")`, `calculate("(1")`.

## Charter (what to explore)

Explore bracket grouping against precedence (same tokens, different bracketing, different result); nesting several levels deep; negation of literals, bracketed expressions, and repeated negation; every bracket malformation (unbalanced open, stray close, empty pair).

## Expected observations (oracle)

**Positive:**
- `calculate("(1 + 2) * 3")` → exactly `9.0` vs `calculate("1 + 2 * 3")` → `7.0` (SPEC §4.3).
- `calculate("-3")` → `-3.0`; `calculate("--3")` → `3.0` (SPEC §2.3).
- `calculate("-(2 + 1)")` → `-3.0`.
- `calculate("((((5))))")` → `5.0` (arbitrary nesting).
- `calculate("(1")` and `calculate("1)")` → raise `ExpressionSyntaxError` (an `ExpressionError` subclass) with correct 0-based `.position`.

**Negative (must NOT happen):**
- `calculate("1 / (2 - 2)")` must NOT return `Infinity` or any number — computed zero divisor must raise `DivisionByZeroError` (SPEC §4.2 `DivisionByZero`, per ADR-004).
- `calculate("+3")` must NOT return `3.0` — unary plus is an `ExpressionSyntaxError` (SPEC §2.3).
- `calculate("()")` must NOT return 0 or be treated as empty — `ExpressionSyntaxError` (SPEC §2.4).

## Session log (append-only)

| Date | Examiner | Verdict | Observations |
|------|----------|---------|--------------|
| 2026-07-05 | nw-user-examiner | PASS | All 11 oracle rows verified: brackets override precedence (9 vs 7), negation/-3 and double negation/--3 correct, bracketed negation -(2+1), deep nesting ((((5)))), unbalanced brackets raise ExpressionSyntaxError with position, division by zero raises DivisionByZeroError (not Infinity), unary plus +3 rejected as error (not 3.0), empty brackets () rejected as error (not 0). |
| 2026-07-05 | nw-user-examiner | PASS | Feature-end examine: all 9 positive + 3 negative oracle rows verified; cross-slice probes with power/functions/nesting; bracket/negation interactions correct. |
