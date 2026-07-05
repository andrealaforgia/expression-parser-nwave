# Slice 06: Messy input fails safely and fast

## Goal

Developer feeds the parser anything — decimals and leading-dot literals, arbitrary whitespace, 10 000-character expressions, 100 levels of nesting — and gets identical correct results or position-accurate typed errors in well under 10 ms per 1 000 characters. Never a crash, never a stack overflow, never NaN/Infinity.

## Learning hypothesis

The NFR envelope (SPEC §6) and lexical completeness (SPEC §2.1, §2.6) can be hardened as a cross-cutting pass over the finished language without changing any slice-01..05 observable result — proven by re-running all prior observations plus property-based invariants (SPEC §7.3).

## Scope

**In:**
- Literals completed: `.5` leading-dot fractions; whitespace inside a number (`1 . 5`) is `SyntaxError` (SPEC §2.1, §2.6).
- Whitespace invariance: `1+2` ≡ `1 + 2` ≡ tab-separated variants (SPEC §7.4).
- Position accuracy audit: every `SyntaxError` across the whole language reports the correct 0-based offset of the offending token.
- Limits: up to 10 000 chars and 100 nesting levels handled; beyond that a `SyntaxError` ("expression too complex") is acceptable; no stack overflow on deeply nested input.
- Performance: parse + evaluate of a 1 000-char expression well under 10 ms; no super-linear behaviour.
- Property invariants (SPEC §7.3): round-trip (pretty-print → re-parse → equivalent AST); `calculate` never returns NaN/±Infinity for any input; `ABS(x) >= 0`; `FLOOR(x) <= x <= CEIL(x)`.
- Determinism: no randomness, no locale sensitivity — `.` is always the decimal separator.

**Out:** any new language construct; scientific notation, thousands separators, hex/octal/binary (SPEC §1/§2.1 exclusions).

## Observable outcome (public API)

| Invocation | Observation |
|---|---|
| `calculate(".5")` | `0.5` |
| `calculate("3.14")` | `3.14` |
| `calculate("1 . 5")` | `SyntaxError` with position |
| `calculate("1+2")` and `calculate("1 + 2")` | identical result `3.0` |
| `calculate("(".repeat(99) + "1" + ")".repeat(99))` | `1.0` — no stack overflow |
| `calculate(<hostile 10 001-char / 150-depth input>)` | typed `SyntaxError` ("expression too complex") — NOT a crash, NOT a stack overflow |
| `calculate(<1 000-char valid expression>)` | correct result in well under 10 ms |
