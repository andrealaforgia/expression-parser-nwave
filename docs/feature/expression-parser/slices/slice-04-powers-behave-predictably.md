# Slice 04: Powers behave predictably

## Goal

Developer raises powers and gets the spec-mandated results: right-associativity (`2 ^ 3 ^ 2` = 512), negation looser than power (`-2 ^ 2` = -4, `(-2) ^ 2` = 4), negation allowed in the exponent (`2 ^ -3` = 0.125), `0 ^ 0` = 1. A non-finite intermediate or final result raises `OverflowError` — never a silent `inf`.

## Learning hypothesis

The asymmetric `power = primary , [ "^" , unary ]` production (SPEC §3) encodes both right-associativity and the negation precedence contract in one grammar rule — validating it closes the operator set with no further grammar-shape risk.

## Scope

**In:**
- Lexer: `^` OPERATOR token.
- Parser: `power` grammar level — base is `primary` (no bare negation), exponent recurses into `unary` (negation allowed), right-associative.
- Evaluator: IEEE-754 exponentiation; `0 ^ 0` → 1 by convention (SPEC §4.2).
- `OverflowError` whenever the result of any evaluation step is non-finite (`10 ^ 1000`), applied to ALL operators from here on, not just `^`.

**Out:** functions, decimals, NFR limits.

## Observable outcome (public API)

| Invocation | Observation |
|---|---|
| `calculate("2 ^ 3 ^ 2")` | `512.0` (right-associative) |
| `calculate("-2 ^ 2")` | `-4.0` |
| `calculate("(-2) ^ 2")` | `4.0` |
| `calculate("2 ^ -3")` | `0.125` |
| `calculate("0 ^ 0")` | `1.0` |
| `calculate("10 ^ 1000")` | `OverflowError` — NOT `inf`, NOT a number |
