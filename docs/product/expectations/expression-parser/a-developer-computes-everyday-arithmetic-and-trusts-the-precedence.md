# Expectation Charter: a-developer-computes-everyday-arithmetic-and-trusts-the-precedence

## Intent

An application developer evaluates everyday `+ - * /` formulas and gets exactly the answers a maths textbook gives — multiplication before addition, left-to-right for equal precedence, real division — and division by zero is a typed refusal, never a bogus number. (Slice 02.)

## Preconditions & start recipe

- Library importable in a scratch script or REPL.
- The library's errors are its own `ExpressionError` family by design (ADR-004) — they are NOT Python's builtin `SyntaxError`/`OverflowError`; catch `ExpressionError` for the whole family.
- Recipe: `calculate("1 + 2 * 3")`, `calculate("10 - 2 - 3")`, `calculate("7 / 2")`, `calculate("1 / 0")`, `calculate("2 +")`.

## Charter (what to explore)

Explore precedence and associativity with mixed-operator chains; explore division edges (fractional results, zero divisor, chained division like `8 / 4 / 2`); explore malformed operator placement (dangling, doubled, leading binary operator).

## Expected observations (oracle)

**Positive:**
- `calculate("1 + 2 * 3")` → exactly `7.0` (SPEC §4.3).
- `calculate("10 - 2 - 3")` → exactly `5.0` (left-associative, SPEC §4.3).
- `calculate("7 / 2")` → exactly `3.5` (real division, SPEC §2.2).
- `calculate("8 / 4 / 2")` → `1.0` (left-associative division).
- `calculate("2 +")` → raises `ExpressionSyntaxError` (an `ExpressionError` subclass) with 0-based `.position` of the dangling `+`.

**Negative (must NOT happen):**
- `calculate("1 / 0")` must NOT return `Infinity`, `inf`, or any number — it must raise `DivisionByZeroError` (SPEC §4.2 `DivisionByZero`, per ADR-004).
- `calculate("7 / 2")` must NOT return `3` (no silent integer division).
- `calculate("2 + + 3")` must NOT be silently accepted — `ExpressionSyntaxError` (unary plus unsupported).

## Session log (append-only)

| date | examiner | verdict | observations |
|------|----------|---------|--------------|
| 2026-07-05 | nw-user-examiner | PASS | All 5 positive rows verified (precedence, associativity, real division, error handling). All 3 negative rows verified (division by zero raises DivisionByZeroError, 7/2=3.5 not 3, doubled operators rejected). Exception hierarchy correct. |
| 2026-07-05 | nw-user-examiner | PASS | Feature-end examine: all 5 positive + 3 negative oracle rows verified; cross-slice probes with power/functions; precedence holds across all compositions. |
