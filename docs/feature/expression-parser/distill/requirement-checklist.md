# Requirement Checklist: expression-parser

Extracted at DISTILL-open from `SPEC.md` (Draft v0.1). One row per requirement.
Category closed set: {ui, e2e, nfr, security, validation, build, functional}.
Coverage marker: an AT covers Rn iff it carries a Gherkin `@covers-Rn` tag or a
`# covers: Rn` comment inside a test/step function body.
Error-class names bind per ADR-004 (ExpressionSyntaxError, DivisionByZeroError,
DomainError, ExpressionOverflowError).

| # | Requirement | Category |
|---|---|---|
| R1 | Integer literals (`42`) are accepted and evaluate to their exact double value (SPEC 2.1) | functional |
| R2 | Decimal literals (`3.14`) are accepted (SPEC 2.1) | functional |
| R3 | Leading-dot fractions (`.5`) are accepted (SPEC 2.1) | functional |
| R4 | Scientific notation, thousands separators, hex/octal/binary literals are rejected as syntax errors (SPEC 2.1) | validation |
| R5 | `^` power: precedence 3 (highest), right-associative (SPEC 2.2) | functional |
| R6 | `*` multiplication: precedence 2, left-associative (SPEC 2.2) | functional |
| R7 | `/` is real floating-point division (`7 / 2` = 3.5): precedence 2, left-associative (SPEC 2.2) | functional |
| R8 | `+` addition: precedence 1, left-associative (SPEC 2.2) | functional |
| R9 | `-` subtraction: precedence 1, left-associative (`8 - 4 - 2` = 2) (SPEC 2.2) | functional |
| R10 | Prefix `-` negates numbers, bracketed groups, and function calls; literals are lexically non-negative — negatives formed only via unary minus (SPEC 2.1, 2.3) | functional |
| R11 | Unary minus binds tighter than `*`/`/` but looser than `^`: `-2 ^ 2` = -4, `(-2) ^ 2` = 4; exponent position accepts unary (`2 ^ -3` valid) (SPEC 2.3, 3) | functional |
| R12 | Repeated negation allowed: `--3` = 3 (SPEC 2.3) | functional |
| R13 | Unary plus (`+3`) is rejected as a syntax error (SPEC 2.3) | validation |
| R14 | Round brackets group sub-expressions and override precedence (SPEC 2.4) | functional |
| R15 | Arbitrary bracket nesting is allowed (SPEC 2.4) | functional |
| R16 | Unbalanced brackets are rejected as a syntax error with position (SPEC 2.4, 4.2) | validation |
| R17 | Empty brackets `()` are rejected as a syntax error (SPEC 2.4, 4.2) | validation |
| R18 | `SQRT` square root: `SQRT(9)` = 3 (SPEC 2.5) | functional |
| R19 | `ABS` absolute value: `ABS(-5)` = 5 (SPEC 2.5) | functional |
| R20 | `CEIL` rounds toward +infinity and returns an integral-valued double: `CEIL(2.1)` = 3.0, `CEIL(-2.5)` = -2.0 (SPEC 2.5, 4.1) | functional |
| R21 | `FLOOR` rounds toward -infinity and returns an integral-valued double: `FLOOR(2.9)` = 2.0, `FLOOR(-2.5)` = -3.0 (SPEC 2.5, 4.1) | functional |
| R22 | Function names are case-insensitive: `sqrt(4)` equivalent to `SQRT(4)` (SPEC 2.5, 7.5) | functional |
| R23 | Adding a new one-argument function is a one-line registry change (SPEC 2.5, 5.3) | build |
| R24 | Functions take exactly one argument written in brackets: `NAME(expr)` (SPEC 2.5, 3) | functional |
| R25 | Whitespace (spaces/tabs) is insignificant between tokens: `1+2` equivalent to `1 + 2`; all whitespace variants of the same expression evaluate identically (SPEC 2.6, 7.4) | functional |
| R26 | Whitespace inside a number (`1 . 5`) or a function name (`SQ RT`) is a syntax error (SPEC 2.6) | validation |
| R27 | Empty input is rejected as a syntax error with a reported position (SPEC 4.2) | validation |
| R28 | An unrecognised token is rejected as a syntax error with a correct 0-based position (SPEC 4.2) | validation |
| R29 | A dangling operator (`2 +`) is rejected as a syntax error with position (SPEC 4.2) | validation |
| R30 | An unknown function name (`FOO(1)`) is rejected as a syntax error with position (SPEC 4.2) | validation |
| R31 | Trailing garbage after a complete expression (`42 abc`) is rejected as a syntax error at the garbage position (SPEC 4.2) | validation |
| R32 | Division by zero (`1 / 0`, `1 / (2 - 2)`) raises the typed DivisionByZero error (SPEC 4.2) | validation |
| R33 | `SQRT` of a negative value raises the typed DomainError (SPEC 4.2) | validation |
| R34 | A non-finite result at any step (`10 ^ 1000`) raises the typed Overflow error (SPEC 4.2) | validation |
| R35 | `0 ^ 0` evaluates to 1 (SPEC 4.2) | functional |
| R36 | Evaluation never returns NaN, +/-Infinity, or a silently wrong value — finite result XOR typed error, for any input string (SPEC 4.2, 7.3) | validation |
| R37 | Worked example: `1 + 2 * 3` = 7 (SPEC 4.3) | e2e |
| R38 | Worked example: `(1 + 2) * 3` = 9 (SPEC 4.3) | e2e |
| R39 | Worked example: `-2 ^ 2` = -4 (SPEC 4.3) | e2e |
| R40 | Worked example: `2 ^ -3` = 0.125 (SPEC 4.3) | e2e |
| R41 | Worked example: `2 ^ 3 ^ 2` = 512 (SPEC 4.3) | e2e |
| R42 | Worked example: `10 - 2 - 3` = 5 (SPEC 4.3) | e2e |
| R43 | Worked example: `SQRT(ABS(-16))` = 4 (SPEC 4.3) | e2e |
| R44 | Worked example: `CEIL(1.2) + FLOOR(1.8)` = 3 (SPEC 4.3) | e2e |
| R45 | Worked example: `-(3 + SQRT(4)) * 2` = -10 (SPEC 4.3) | e2e |
| R46 | Expressions up to 10 000 characters are handled; beyond that an "expression too complex" syntax error is acceptable (SPEC 6, D14) | nfr |
| R47 | 100 levels of bracket nesting are handled; the parser never crashes with a stack overflow on deeply nested input (SPEC 6, D14) | nfr |
| R48 | Parsing + evaluating a 1 000-character expression completes in well under 10 ms; no super-linear behaviour on any input (SPEC 6) | nfr |
| R49 | Determinism: no randomness, no locale sensitivity; `.` is always the decimal separator (SPEC 6) | nfr |
| R50 | Round-trip property: for any generated valid AST, `to_source` then re-parse yields an equivalent AST (SPEC 7.3, D16) | functional |
| R51 | Properties: `ABS(x) >= 0` and `FLOOR(x) <= x <= CEIL(x)` for all finite results (SPEC 7.3) | functional |
| R52 | `parse` and `evaluate` are usable as separate steps; `calculate` = parse + evaluate; the API is pure and stateless — same input, same output, no I/O (SPEC 5.1, 5.2) | functional |

## Coverage status (updated at slice-06 authoring — all slices now on disk)

- **51/52 rows carry an AT coverage marker** (`@covers-Rn` Gherkin tags across
  `tests/acceptance/expression-parser/*.feature` slices 01-06, plus `# covers: Rn`
  body comments in `tests/property/test_spec_properties.py` and
  `tests/nfr/test_limits_and_performance.py`).
- **R23 (one-line function extensibility, build) is deliberately NOT AT-covered** —
  witnessed by the DELIVER feature-end KPI-5 demonstration (add `ROUND`; diff shows a
  `functions.py` entry only). Visible-by-design gap, not an omission. Registry
  closedness is observably pinned by R30 (`FOO(1)` rejection).
- Row moves during delivery (recorded in the feature-delta Scenario List): R2 pulled
  slice-06 -> slice-05 (decimals needed by the R44 worked example); R26 split
  (function-name half slice-05, number half slice-06); R32 bracketed variant
  slice-02 -> slice-03.
- Categories: functional/validation/e2e/nfr covered by ATs; build = R23 (see above);
  ui/security = no rows exist in SPEC (recorded, not silently absent).
