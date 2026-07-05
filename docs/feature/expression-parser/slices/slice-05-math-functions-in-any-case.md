# Slice 05: Math functions work in any letter case

## Goal

Developer calls `SQRT`, `ABS`, `CEIL`, `FLOOR` — in any letter case (`sqrt(4)` ≡ `SQRT(4)`) — and composes them (`SQRT(ABS(-16))` = 4). `SQRT` of a negative raises `DomainError`; an unknown function name (`FOO(1)`) raises `SyntaxError` with position. Adding a new one-arg function is a one-line registry change.

## Learning hypothesis

A single name → (arity, implementation, domain check) registry table shared by lexer/parser (name recognition) and evaluator (application) satisfies SPEC §5.3 extensibility: `ROUND` or `LOG` lands by touching only that table plus tests.

## Scope

**In:**
- Lexer: FUNCTION token, case-insensitive name recognition; whitespace inside a name (`SQ RT`) is `SyntaxError`.
- Parser: `FunctionCall(name, argument)` AST node; exactly one bracketed argument reusing slice-03 bracket handling.
- Evaluator: registry lookup + domain check + application. `CEIL(-2.5)` = -2, `FLOOR(-2.5)` = -3 (toward +∞/−∞). `CEIL`/`FLOOR` return integral-valued doubles (`3.0`).
- `DomainError` for `SQRT(-1)`; `SyntaxError` + position for unknown names and malformed calls (`SQRT 4`, `SQRT()`).
- Registry designed so a fifth function requires one table line + tests only (demonstrated in DELIVER, KPI 5).

**Out:** multi-argument functions, user-defined functions (SPEC §1), decimals (slice-06 — but `CEIL(2.1)` needs decimal literals, so this slice depends on decimal-literal lexing IF ordered after slice-06; instead, this slice includes the minimal decimal-literal lexing (`digits "." digits`) needed for its own examples, and slice-06 completes leading-dot and whitespace-in-number rules).

## Observable outcome (public API)

| Invocation | Observation |
|---|---|
| `calculate("SQRT(9)")` | `3.0` |
| `calculate("sqrt(4)")` | `2.0` (case-insensitive) |
| `calculate("SQRT(ABS(-16))")` | `4.0` |
| `calculate("CEIL(1.2) + FLOOR(1.8)")` | `3.0` |
| `calculate("CEIL(-2.5)")` | `-2.0` |
| `calculate("FLOOR(-2.5)")` | `-3.0` |
| `calculate("-(3 + SQRT(4)) * 2")` | `-10.0` |
| `calculate("SQRT(-1)")` | `DomainError` — NOT `NaN` |
| `calculate("FOO(1)")` | `SyntaxError` (unknown function) with position |
