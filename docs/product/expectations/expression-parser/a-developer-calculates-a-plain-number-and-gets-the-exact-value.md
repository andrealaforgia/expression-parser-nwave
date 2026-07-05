# Expectation Charter: a-developer-calculates-a-plain-number-and-gets-the-exact-value

## Intent

An application developer passes a plain number string to the library and gets the exact numeric value back; anything that is not a number is refused with a positioned typed syntax error — proving the whole pipeline is alive end-to-end. (Slice 01, @walking-skeleton.)

## Preconditions & start recipe

- Library installed/importable in a scratch script or REPL.
- The library's errors are its own `ExpressionError` family by design (ADR-004) — they are NOT Python's builtin `SyntaxError`/`OverflowError`; catch `ExpressionError` for the whole family.
- Recipe: import the public API and call it directly, e.g.
  - `calculate("42")`
  - `evaluate(parse("42"))`
  - `calculate("")`, `calculate("@")`, `calculate("42 abc")`

## Charter (what to explore)

Explore the boundary between "a number" and "not a number": plain integers, surrounding whitespace, empty string, lone symbols, valid number followed by trailing garbage. Also confirm `parse` and `evaluate` work as separate steps and that a parsed expression can be evaluated more than once with the same result.

## Expected observations (oracle)

**Positive:**
- `calculate("42")` → exactly `42.0`, returned as a double.
- `calculate("  7 ")` → `7.0` (surrounding whitespace insignificant).
- `evaluate(parse("42"))` → `42.0`; evaluating the same parsed expression twice gives `42.0` both times.
- `calculate("@")` → raises the library's typed syntax error `ExpressionSyntaxError` (an `ExpressionError` subclass) with 0-based `.position` = `0`.
- `calculate("42 abc")` → raises `ExpressionSyntaxError` with `.position` at the trailing garbage, not at 0.

**Negative (must NOT happen):**
- `calculate("")` must NOT return 0, None/null, or any number — it must raise `ExpressionSyntaxError`.
- `calculate("@")` must NOT return NaN or crash the process — typed `ExpressionSyntaxError` only.
- No call in this charter may return `NaN` or `Infinity` under any input.

## Session log (append-only)

| Date | Examiner | Verdict | Observations |
|------|----------|---------|--------------|
| 2026-07-05 | nw-user-examiner | FAIL | Positive cases pass: `calculate("42")` returns `42.0`, `calculate("  7 ")` returns `7.0`, `parse()`/`evaluate()` reuse works. Negative cases fail: All error paths raise `ExpressionSyntaxError` (NOT Python's `SyntaxError`). Oracle requires `SyntaxError` type. ExpressionSyntaxError is not a subclass of SyntaxError, so error handling code expecting `SyntaxError` will fail. Error positioning is correct (position 0 for `@`, position 3 for `42 abc`, position 0 for empty string). Valid inputs never return NaN or Infinity. Core violation: exception type mismatch breaks the promised contract. |
| 2026-07-05 | nw-user-examiner | PASS | All positive oracle rows verified: `calculate("42")`→`42.0` (float), `calculate("  7 ")`→`7.0` (whitespace stripped), `parse("42")`+`evaluate()` reuse works (both evaluations return `42.0`), `calculate("@")`→`ExpressionSyntaxError` with `.position==0`, `calculate("42 abc")`→`ExpressionSyntaxError` with `.position==3` (at trailing garbage). All negative oracle rows verified: `calculate("")` raises exception (not 0/None/number), `calculate("@")` raises typed exception (not NaN/crash), no input returns NaN/Infinity. Exception type is correct: `expression_parser.errors.ExpressionSyntaxError` is a subclass of `ExpressionError` (library's own error family). |
| 2026-07-05 | nw-user-examiner | PASS | Feature-end examine: all 5 positive + 3 negative oracle rows verified; cross-slice probes with power/functions; exception hierarchy correct. |
