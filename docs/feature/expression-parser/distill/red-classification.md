# RED Classification: expression-parser

## Slice-04 (current — active-RED)

Run: `uv run pytest tests/acceptance -q` — **10 failed (slice-04), 27 passed (slices 01-03 GREEN)**, 0 collection errors, 0 skipped. `uv run ruff check .` clean; `uv run mypy --strict tests/acceptance` clean (steps typed `dict[str, object]`; `py.typed` marker added to the strict-typed package).
Verdict: **all 10 RED-for-right-reason (MISSING_FUNCTIONALITY). Zero BROKEN. Zero SKIPPED. Zero born-green. Handoff to DELIVER unblocked.**

Failure mechanism: the shipped slice-03 lexer rejects `^` as
`ExpressionSyntaxError("unrecognised character '^'")` — the power operator is the missing
functionality; every failure is a step-level `AssertionError` at the port boundary.

| Scenario | Failure | Classification |
|---|---|---|
| A tower of powers is worked right to left | `AssertionError: formula was unexpectedly rejected: ExpressionSyntaxError("unrecognised character '^'")` | MISSING_FUNCTIONALITY ✅ |
| The power is done before the multiplication | same | MISSING_FUNCTIONALITY ✅ |
| A leading minus applies after the power | same | MISSING_FUNCTIONALITY ✅ |
| Bracketing the minus makes it part of the base | same | MISSING_FUNCTIONALITY ✅ |
| A negative exponent gives the reciprocal | same | MISSING_FUNCTIONALITY ✅ |
| Zero to the power of zero is one | same | MISSING_FUNCTIONALITY ✅ |
| A result too large to represent is refused | `AssertionError: expected ExpressionOverflowError, got ExpressionSyntaxError` | MISSING_FUNCTIONALITY ✅ |
| An oversized result is refused even in the middle of a formula | same | MISSING_FUNCTIONALITY ✅ |
| Zero raised to a negative power is mathematically undefined | `AssertionError: expected DomainError, got ExpressionSyntaxError` (OQ1 pin: `0 ^ -1` → DomainError per D15) | MISSING_FUNCTIONALITY ✅ |
| A power missing its exponent is rejected where the exponent should be | `AssertionError: expected position 3, got 2` | MISSING_FUNCTIONALITY ✅ |

GREEN = lexer emits `^` operator token; parser implements `power = primary ["^" unary]`
(right-assoc, D18 grammar — dangling exponent rejected at end-of-input offset); evaluator
applies `math.pow` with the D15 translation `{ValueError → DomainError, OverflowError →
ExpressionOverflowError}`, `math.isfinite` check after every step, `0^0 = 1.0`.

## Slice-03 (shipped d6f7e7c — GREEN, historical)

Run: `uv run pytest tests/acceptance -q` — **10 failed (slice-03), 17 passed (slices 01-02 GREEN + 1 slice-03 born-green)**, 0 collection errors, 0 skipped. `uv run ruff check .` clean.
Verdict: **10/11 RED-for-right-reason (MISSING_FUNCTIONALITY) + 1 ALREADY_SATISFIED regression pin. Zero BROKEN. Zero SKIPPED. Zero wrong-reason. Handoff to DELIVER unblocked.**

Failure mechanisms: the shipped slice-02 lexer rejects `(` `)` as
`ExpressionSyntaxError("unrecognised character ...")`; `-` lexes as a binary OPERATOR so a
leading/prefix minus fails at parse level (`"expected a number"`). Brackets + unary negation
are the missing functionality; every failure is a step-level `AssertionError` at the port boundary.

| Scenario | Failure | Classification |
|---|---|---|
| Brackets change the order of calculation | `AssertionError: formula was unexpectedly rejected: ExpressionSyntaxError("unrecognised character '('")` | MISSING_FUNCTIONALITY ✅ |
| Brackets nest inside brackets | same | MISSING_FUNCTIONALITY ✅ |
| A leading minus negates a number | `AssertionError: formula was unexpectedly rejected: ExpressionSyntaxError('expected a number')` | MISSING_FUNCTIONALITY ✅ |
| A leading minus negates a whole bracketed group | same | MISSING_FUNCTIONALITY ✅ |
| Negating twice restores the original value | same | MISSING_FUNCTIONALITY ✅ |
| A negated number can stand inside a product | same | MISSING_FUNCTIONALITY ✅ |
| A leading plus is not a valid way to write a number | PASSED at authoring — shipped slice-02 grammar already rejects leading `+` at position 0 (structural byproduct) | ALREADY_SATISFIED ✅ (born-green regression pin — DELIVER must keep it green; nothing to implement) |
| Empty brackets are rejected where the content is missing | `AssertionError: expected position 1, got 0` (lexer rejects `'('` itself; empty-bracket rule missing) | MISSING_FUNCTIONALITY ✅ |
| A bracket left open is rejected where the closing bracket is missing | `AssertionError: expected position 2, got 0` | MISSING_FUNCTIONALITY ✅ |
| A closing bracket that was never opened is rejected at that bracket | `AssertionError: expected position 11, got 0` | MISSING_FUNCTIONALITY ✅ |
| A division that only becomes zero inside brackets is still refused | `AssertionError: expected DivisionByZeroError, got ExpressionSyntaxError` | MISSING_FUNCTIONALITY ✅ |

GREEN = lexer emits LPAREN/RPAREN tokens; parser implements `primary` (bracketed
expression, empty-bracket + unbalanced-bracket rules at the pinned positions) and
`unary` (`"-" unary`, unary plus stays rejected) per the D18 grammar; evaluator adds
`UnaryNegation`. Bracketed `1 / (2 - 2)` then reaches the D15 `== 0.0` pre-check →
`DivisionByZeroError`.

## Slice-02 (shipped f5fecb8 — GREEN, historical)

Run: `uv run pytest tests/acceptance -q` — **10 failed (slice-02), 6 passed (slice-01 GREEN)**, 0 collection errors, 0 skipped. `uv run ruff check .` clean.
Verdict: **all 10 RED-for-right-reason (MISSING_FUNCTIONALITY). Zero BROKEN. Zero SKIPPED. Handoff to DELIVER unblocked.**

Failure mechanism: the shipped slice-01 lexer rejects `+ - * /` as
`ExpressionSyntaxError("unrecognised character ...")` — operators are the missing
functionality; every failure surfaces as a step-level `AssertionError` at the port boundary.

| Scenario | Failure | Classification |
|---|---|---|
| Multiplication is done before addition | `AssertionError: formula was unexpectedly rejected: ExpressionSyntaxError("unrecognised character '+'")` | MISSING_FUNCTIONALITY ✅ |
| A product of two numbers is exact | same (`'*'`) | MISSING_FUNCTIONALITY ✅ |
| Division gives the exact fractional answer | same (`'/'`) | MISSING_FUNCTIONALITY ✅ |
| A chain of divisions is worked left to right | same (`'/'`) | MISSING_FUNCTIONALITY ✅ |
| A chain of subtractions is worked left to right | same (`'-'`) | MISSING_FUNCTIONALITY ✅ |
| Subtracting twice takes each amount off in turn | same (`'-'`) | MISSING_FUNCTIONALITY ✅ |
| Dividing by zero is refused with a dedicated error | `AssertionError: expected DivisionByZeroError, got ExpressionSyntaxError` | MISSING_FUNCTIONALITY ✅ |
| A division by zero anywhere in the formula is refused | same | MISSING_FUNCTIONALITY ✅ |
| A formula ending in an operator is rejected where the number is missing | `AssertionError: expected position 3, got 2` (lexer rejects `'+'` itself; dangling-operand rule missing) | MISSING_FUNCTIONALITY ✅ |
| An operator in place of a number is rejected at that operator | `AssertionError: expected position 4, got 2` | MISSING_FUNCTIONALITY ✅ |

GREEN = lexer emits `+ - * /` operator tokens; parser implements expression/term
precedence levels (left-assoc, D18); evaluator computes `+ - *` and real `/` with the
`== 0.0` right-operand pre-check → `DivisionByZeroError` (D15); dangling/misplaced
operators raise `ExpressionSyntaxError` at the pinned positions (see feature-delta
Scenario List position pins).

## Slice-01 (shipped 57ad5dc — GREEN, historical)

Authored-time run: 6 failed, 0 errors, 0 skipped — all `NotImplementedError: __SCAFFOLD__ slice-01` from the API stubs (`__init__.py` scaffold; `errors.py` was contract, not scaffold).

| Scenario | Failure at authoring | Classification |
|---|---|---|
| A whole-number formula returns its exact numeric value | `NotImplementedError: __SCAFFOLD__ slice-01` from `calculate` | MISSING_FUNCTIONALITY ✅ |
| Spaces around a formula do not change its result | same | MISSING_FUNCTIONALITY ✅ |
| A formula can be checked first and evaluated afterwards | same, from `parse` | MISSING_FUNCTIONALITY ✅ |
| An empty formula is rejected, pointing at the start | same | MISSING_FUNCTIONALITY ✅ |
| A formula made of an unrecognisable character is rejected at that character | same | MISSING_FUNCTIONALITY ✅ |
| Text after a complete formula is rejected at the leftover text | same | MISSING_FUNCTIONALITY ✅ |
