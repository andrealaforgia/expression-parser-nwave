# RED Classification: expression-parser

## Slice-02 (current — active-RED)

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
