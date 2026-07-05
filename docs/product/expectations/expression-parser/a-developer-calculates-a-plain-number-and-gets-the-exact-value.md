# Expectation Charter: a-developer-calculates-a-plain-number-and-gets-the-exact-value

## Intent

An application developer passes a plain number string to the library and gets the exact numeric value back; anything that is not a number is refused with a positioned SyntaxError — proving the whole pipeline is alive end-to-end. (Slice 01, @walking-skeleton.)

## Preconditions & start recipe

- Library installed/importable in a scratch script or REPL.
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
- `calculate("@")` → `SyntaxError` whose reported position is `0`.
- `calculate("42 abc")` → `SyntaxError` positioned at the trailing garbage, not at 0.

**Negative (must NOT happen):**
- `calculate("")` must NOT return 0, None/null, or any number — it must raise `SyntaxError`.
- `calculate("@")` must NOT return NaN or crash the process — typed `SyntaxError` only.
- No call in this charter may return `NaN` or `Infinity` under any input.

## Session log (append-only)
