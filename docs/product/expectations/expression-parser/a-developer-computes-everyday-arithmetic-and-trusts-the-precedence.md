# Expectation Charter: a-developer-computes-everyday-arithmetic-and-trusts-the-precedence

## Intent

An application developer evaluates everyday `+ - * /` formulas and gets exactly the answers a maths textbook gives — multiplication before addition, left-to-right for equal precedence, real division — and division by zero is a typed refusal, never a bogus number. (Slice 02.)

## Preconditions & start recipe

- Library importable in a scratch script or REPL.
- Recipe: `calculate("1 + 2 * 3")`, `calculate("10 - 2 - 3")`, `calculate("7 / 2")`, `calculate("1 / 0")`, `calculate("2 +")`.

## Charter (what to explore)

Explore precedence and associativity with mixed-operator chains; explore division edges (fractional results, zero divisor, chained division like `8 / 4 / 2`); explore malformed operator placement (dangling, doubled, leading binary operator).

## Expected observations (oracle)

**Positive:**
- `calculate("1 + 2 * 3")` → exactly `7.0` (SPEC §4.3).
- `calculate("10 - 2 - 3")` → exactly `5.0` (left-associative, SPEC §4.3).
- `calculate("7 / 2")` → exactly `3.5` (real division, SPEC §2.2).
- `calculate("8 / 4 / 2")` → `1.0` (left-associative division).
- `calculate("2 +")` → `SyntaxError` with the position of the dangling `+`.

**Negative (must NOT happen):**
- `calculate("1 / 0")` must NOT return `Infinity`, `inf`, or any number — it must raise `DivisionByZero` (SPEC §4.2).
- `calculate("7 / 2")` must NOT return `3` (no silent integer division).
- `calculate("2 + + 3")` must NOT be silently accepted — `SyntaxError` (unary plus unsupported).

## Session log (append-only)
