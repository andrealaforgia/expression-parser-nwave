# Expectation Charter: a-developer-uses-math-functions-in-any-letter-case

## Intent

An application developer calls SQRT/ABS/CEIL/FLOOR in whatever letter case they prefer, composes them freely inside formulas, and gets typed refusals for domain violations and unknown names — never NaN, never a guess. (Slice 05.)

## Preconditions & start recipe

- Library importable in a scratch script or REPL.
- The library's errors are its own `ExpressionError` family by design (ADR-004) — they are NOT Python's builtin `SyntaxError`/`OverflowError`; catch `ExpressionError` for the whole family.
- Recipe: `calculate("SQRT(9)")`, `calculate("sqrt(4)")`, `calculate("Sqrt(4)")`, `calculate("SQRT(ABS(-16))")`, `calculate("CEIL(1.2) + FLOOR(1.8)")`, `calculate("CEIL(-2.5)")`, `calculate("FLOOR(-2.5)")`, `calculate("-(3 + SQRT(4)) * 2")`, `calculate("SQRT(-1)")`, `calculate("FOO(1)")`, `calculate("SQ RT(4)")`.

## Charter (what to explore)

Explore case variants (upper, lower, mixed); function composition and functions embedded in larger expressions; the negative-argument rounding direction of CEIL/FLOOR; domain violations; unknown and malformed function names.

## Expected observations (oracle)

**Positive:**
- `calculate("SQRT(9)")` → `3.0`; `calculate("sqrt(4)")` and `calculate("Sqrt(4)")` → `2.0` (case-insensitive, SPEC §2.5/§7.5).
- `calculate("SQRT(ABS(-16))")` → exactly `4.0` (SPEC §4.3).
- `calculate("CEIL(1.2) + FLOOR(1.8)")` → exactly `3.0` (SPEC §4.3).
- `calculate("CEIL(-2.5)")` → `-2.0` and `calculate("FLOOR(-2.5)")` → `-3.0` (toward +∞/−∞, SPEC §2.5).
- `calculate("-(3 + SQRT(4)) * 2")` → exactly `-10.0` (SPEC §4.3).
- `calculate("FOO(1)")` → raises `ExpressionSyntaxError` (unknown function name; an `ExpressionError` subclass) with 0-based `.position` at the name.

**Negative (must NOT happen):**
- `calculate("SQRT(-1)")` must NOT return `NaN` or any number — it must raise `DomainError` (an `ExpressionError` subclass; SPEC §4.2, per ADR-004).
- `calculate("CEIL(-2.5)")` must NOT return `-3.0` (rounding away from zero is a wrong value).
- `calculate("SQ RT(4)")` must NOT be accepted — whitespace inside a function name is an `ExpressionSyntaxError` (SPEC §2.6).
- `calculate("FOO(1)")` must NOT fall back to any default or return the argument unchanged.

## Session log (append-only)

| Date | Examiner | Verdict | Observations |
|------|----------|---------|--------------|
| 2026-07-05 | nw-user-examiner | PASS | All 9 positive oracle rows verified: case-insensitivity (SQRT/sqrt/Sqrt, CEIL/ceil, FLOOR/floor), nested composition (SQRT(ABS(...))), complex expressions with operators, correct rounding direction (CEIL→+∞, FLOOR→−∞). All 4 negative rows verified: SQRT(-1) raises DomainError not NaN; CEIL(-2.5) returns -2.0 not -3.0; whitespace in function name (SQ RT) raises ExpressionSyntaxError; unknown function (FOO) raises ExpressionSyntaxError not fallback. All errors are ExpressionError subclasses. |
| 2026-07-05 | nw-user-examiner | PASS | Feature-end examine: all 9 positive + 4 negative oracle rows verified; cross-slice probes with power/brackets/negation; case-insensitivity confirmed across all contexts. |
