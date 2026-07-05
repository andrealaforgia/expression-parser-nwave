# Expectation Charter: a-developer-raises-powers-and-gets-the-spec-answers

## Intent

An application developer uses the power operator and gets the exact spec-mandated results — right-associativity, the subtle negation/power precedence, fractional exponent results, the `0^0 = 1` convention — and an astronomically large result is a typed overflow error, never a silent `inf`. (Slice 04.)

## Preconditions & start recipe

- Library importable in a scratch script or REPL.
- The library's errors are its own `ExpressionError` family by design (ADR-004) — they are NOT Python's builtin `SyntaxError`/`OverflowError`; catch `ExpressionError` for the whole family.
- Recipe: `calculate("2 ^ 3 ^ 2")`, `calculate("-2 ^ 2")`, `calculate("(-2) ^ 2")`, `calculate("2 ^ -3")`, `calculate("0 ^ 0")`, `calculate("10 ^ 1000")`.

## Charter (what to explore)

Explore associativity with chained powers; the four-way interplay of `-` and `^` (`-2^2`, `(-2)^2`, `2^-3`, `-2^-2`); overflow from a single power step and from a power buried mid-expression (`1 + 10 ^ 1000`).

## Expected observations (oracle)

**Positive:**
- `calculate("2 ^ 3 ^ 2")` → exactly `512.0`, not 64.0 (right-associative, SPEC §2.2/§4.3).
- `calculate("-2 ^ 2")` → exactly `-4.0`; `calculate("(-2) ^ 2")` → `4.0` (SPEC §2.3).
- `calculate("2 ^ -3")` → exactly `0.125` (SPEC §4.3).
- `calculate("0 ^ 0")` → `1.0` (SPEC §4.2 convention).

**Negative (must NOT happen):**
- `calculate("10 ^ 1000")` must NOT silently return `inf`/`Infinity` or any number — it must raise `ExpressionOverflowError` (an `ExpressionError` subclass; SPEC §4.2 `OverflowError`, per ADR-004 — NOT Python's builtin `OverflowError`).
- `calculate("1 + 10 ^ 1000")` must NOT return a number either — non-finite at ANY step raises `ExpressionOverflowError`.
- `calculate("2 ^ 3 ^ 2")` must NOT return `64.0` (that would be silent left-associativity — a wrong value, worse than an error).

## Session log (append-only)

| date | examiner | verdict | observations |
|---|---|---|---|
| 2026-07-05 | nw-user-examiner | PASS | All 5 positive oracle rows passed: right-associativity (512.0), negation precedence (-4.0), parentheses override (4.0), negative exponent (0.125), 0^0 convention (1.0). All 3 negative rows held: overflow raises ExpressionOverflowError (not inf), overflow in expression raises error, left-associativity confirmed not returned. |
| 2026-07-05 | nw-user-examiner | PASS | Feature-end examine: all 5 positive + 3 negative oracle rows verified; cross-slice probes with functions/brackets/negation; right-associativity held across all variants. |
