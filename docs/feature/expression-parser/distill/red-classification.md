# RED Classification: expression-parser

## Slice-06 Phase C reloop, cycle 1 (AT_GAP_IN_DELIVERY_SCOPE — current)

Crafter's A_GREEN flagged a residual: the D14 depth guard covers bracket/function
nesting, but two grammar recursions were un-guarded and un-pinned. Two new `@error
@covers-R47` scenarios added to `milestone-6-hardening.feature`; both formulas stay
within the 10 000-char length limit so they isolate RECURSION depth, not length.

Run: `uv run pytest tests/acceptance tests/property tests/nfr -q` — **2 failed (the 2 new scenarios), 68 passed (everything previously green stays green)**, 0 collection errors, 0 skipped. `ruff check` + `mypy --strict` clean.
Verdict: **2/2 RED-for-right-reason (MISSING_FUNCTIONALITY, crash captured). Zero regressions. Reloop scope closed.**

| Scenario | Formula | Failure | Classification |
|---|---|---|---|
| An absurdly long chain of minus signs is refused, never a crash | `"-" * 5000 + "7"` (5 001 chars) | `AssertionError: expected ExpressionSyntaxError('expression too complex'), got RecursionError` — un-guarded `_parse_unary` recursion | MISSING_FUNCTIONALITY ✅ (crash noted) |
| A power tower stacked beyond reason is refused, never a crash | `"2^" * 3000 + "2"` (6 001 chars) | same — un-guarded right-associative exponent recursion | MISSING_FUNCTIONALITY ✅ (crash noted) |

GREEN = the D14 depth accounting extends to ALL grammar recursion (unary chains and
exponent towers included), raising typed `ExpressionSyntaxError("expression too
complex")` — never `RecursionError` (SPEC 6).

## Slice-06 initial authoring (historical for this reloop)

Run: `uv run pytest tests/acceptance tests/property tests/nfr -q` — **7 failed (slice-06), 61 passed (49 shipped GREEN + 12 slice-06 born-green pins)**, 0 collection errors, 0 skipped. `uv run ruff check .` clean; `uv run mypy --strict tests/acceptance tests/property tests/nfr` clean.
Verdict: **7/19 RED-for-right-reason (MISSING_FUNCTIONALITY) + 12 ALREADY_SATISFIED/COINCIDENTAL pins. Zero BROKEN (the two propagated RecursionErrors ARE the defect under test, not fixture bugs). Zero SKIPPED. Handoff to DELIVER unblocked.**

Missing functionality: leading-dot lexing, D14 length/depth guards ("expression too complex"), non-crashing evaluation of long/deep parse trees (the shipped recursive evaluator RecursionErrors on a left-deep 2500-term sum), and `printer.py::to_source` (stub raises NotImplementedError).

| Test | Failure | Classification |
|---|---|---|
| A fraction can be written with a leading dot | `AssertionError: formula was unexpectedly rejected: ExpressionSyntaxError("unrecognised character '.'")` | MISSING_FUNCTIONALITY ✅ |
| Brackets nested beyond the limit are refused, never a crash | `AssertionError: expected ExpressionSyntaxError('expression too complex'), got RecursionError` (crash captured by the step) | MISSING_FUNCTIONALITY ✅ (crash noted — depth guard absent) |
| A formula just under ten thousand characters is handled | `AssertionError: formula was unexpectedly rejected: RecursionError` — recursive evaluator overflows on a left-deep 2500-term tree | MISSING_FUNCTIONALITY ✅ (crash noted — R46 requires handling; iterative evaluation or equivalent needed) |
| A formula longer than ten thousand characters is refused | `AssertionError: expected ExpressionSyntaxError('expression too complex'), got RecursionError` | MISSING_FUNCTIONALITY ✅ (length guard absent) |
| `test_round_trip_via_to_source` | `NotImplementedError: to_source is implemented in slice-06` (falsifying example: `NumberLiteral(0.0)`) | MISSING_FUNCTIONALITY ✅ (printer.py; canonical form pinned in the module docstring — OQ3) |
| `test_nesting_beyond_limit_never_stack_overflows` (nfr) | raw `RecursionError` propagates — deliberately uncaught: "no RecursionError" IS the invariant | MISSING_FUNCTIONALITY ✅ (crash noted) |
| `test_input_at_10000_char_limit_is_handled` (nfr) | raw `RecursionError` propagates | MISSING_FUNCTIONALITY ✅ (crash noted) |

Born-green pins (12 — nothing to implement, DELIVER must keep green): no-space + extra-space whitespace variants (R25, lexer skipped whitespace since slice-01); `1 . 5` → 2, `1.` → 1, `2e10` → 1 (class+position coincide with the final rejection offsets); 100-deep nesting handled (Gherkin + nfr — current recursion headroom suffices at the limit); determinism (R49); perf budget `<10ms/1k chars` (R48, median ~well under); `finite-or-typed-error` (R36 — div-zero/overflow guards shipped slices 02/04); `ABS >= 0` + `FLOOR <= x <= CEIL` (R51 — functions shipped slice-05).

GREEN = lexer accepts `.digits` and rejects malformed decimals at the pinned offsets; D14 guards `MAX_SOURCE_LENGTH = 10_000` / `MAX_NESTING_DEPTH = 100` raising `ExpressionSyntaxError("expression too complex")`; evaluation survives 10k-char inputs without stack overflow (iterative walk or bounded recursion, ADR-002); `printer.py::to_source` implemented to the pinned canonical form: numbers `str(value)`, functions `NAME(inner)` UPPERCASE, unary `(-inner)`, binary `(left op right)` fully bracketed.

## Slice-05 (shipped 2b164d4 — GREEN, historical)

Run: `uv run pytest tests/acceptance -q` — **10 failed (slice-05), 39 passed (slices 01-04 GREEN + 2 slice-05 coincidental-green)**, 0 collection errors, 0 skipped. `uv run ruff check .` clean; `uv run mypy --strict tests/acceptance` clean.
Verdict: **10/12 RED-for-right-reason (MISSING_FUNCTIONALITY) + 2 COINCIDENTAL_GREEN observable pins. Zero BROKEN. Zero SKIPPED. Zero wrong-reason. Handoff to DELIVER unblocked.**

Failure mechanism: the shipped slice-04 lexer rejects letters as
`ExpressionSyntaxError("unrecognised character 'S'/'C'/'F'/'s'")` — function-name lexing +
the FUNCTIONS registry + decimal (`digits.digits`) literals are the missing functionality;
every failure is a step-level `AssertionError` at the port boundary.

| Scenario | Failure | Classification |
|---|---|---|
| The square root of nine is three | `AssertionError: formula was unexpectedly rejected: ExpressionSyntaxError("unrecognised character 'S'")` | MISSING_FUNCTIONALITY ✅ |
| A function name works in any letter case | same (`'s'`) | MISSING_FUNCTIONALITY ✅ |
| Rounding up a negative number moves toward zero | same (`'C'`) | MISSING_FUNCTIONALITY ✅ |
| Rounding down a negative number moves away from zero | same (`'F'`) | MISSING_FUNCTIONALITY ✅ |
| Functions compose from the inside out | same (`'S'`) | MISSING_FUNCTIONALITY ✅ |
| Rounding up and rounding down decimals add to a whole number | same (`'C'`; also needs decimal lexing) | MISSING_FUNCTIONALITY ✅ |
| A negated function result takes part in a bigger formula | same (`'S'`) | MISSING_FUNCTIONALITY ✅ |
| An unknown function name is rejected where the name starts | PASSED at authoring — unrecognised-letter `'F'` at 0 coincides in class+position with the final unknown-name rejection at 0 | COINCIDENTAL_GREEN ✅ (observable-contract pin — DELIVER must keep it green while swapping the mechanism to a registry lookup) |
| The square root of a negative number is mathematically undefined | `AssertionError: expected DomainError, got ExpressionSyntaxError` | MISSING_FUNCTIONALITY ✅ |
| A function name broken by a space is not recognised | PASSED at authoring — unrecognised-letter `'S'` at 0 coincides with the final unknown-name (`SQ`) rejection at 0 | COINCIDENTAL_GREEN ✅ (observable-contract pin) |
| A function without its brackets is rejected where the bracket should be | `AssertionError: expected position 5, got 0` | MISSING_FUNCTIONALITY ✅ |
| A function with nothing between its brackets is rejected | `AssertionError: expected position 5, got 0` | MISSING_FUNCTIONALITY ✅ |

GREEN = lexer reads identifiers (validated against `FUNCTIONS`, D13 — unknown/broken names
rejected at name-start offset) + `digits.digits` decimals; parser adds
`function "(" expression ")"` primary (missing `(` / empty argument rejected at the pinned
offsets); evaluator applies `domain_check` (SQRT negative → `DomainError`) + implementation
via the registry; `.upper()` lookup gives case-insensitivity. R23 (one-line extensibility)
is NOT AT-witnessed — feature-end KPI-5 demo owns it.

## Slice-04 (shipped c1d789a — GREEN, historical)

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
