# Expectation Charter: a-developer-feeds-hostile-input-and-the-library-never-crashes

## Intent

An application developer throws messy, huge, and hostile input at the library — decimals, leading-dot fractions, weird whitespace, 10 000-character formulas, brackets nested 100+ deep — and always gets either the exact right number, fast, or a position-accurate typed error. Never a crash, a stack overflow, a NaN, or a slow response. (Slice 06.)

## Preconditions & start recipe

- Library importable in a scratch script or REPL; ability to build long strings programmatically (e.g. `"(" * 99 + "1" + ")" * 99`).
- The library's errors are its own `ExpressionError` family by design (ADR-004) — they are NOT Python's builtin `SyntaxError`/`OverflowError`; catch `ExpressionError` for the whole family.
- Recipe: `calculate(".5")`, `calculate("3.14")`, `calculate("1 . 5")`, `calculate("1+2")` vs `calculate("1 + 2")` vs tab-separated variant, `calculate("(" * 99 + "1" + ")" * 99)`, `calculate("(" * 150 + "1" + ")" * 150)`, timed `calculate(<~1 000-char valid chain like "1+2+3+...">)`.

## Charter (what to explore)

Explore literal edges (leading dot, trailing dot, split number); whitespace invariance across spaces/tabs/none; depth and length limits just inside and just beyond the guaranteed envelope; wall-clock timing of a 1 000-char expression; error-position accuracy on inputs where the offending token sits deep inside the string.

## Expected observations (oracle)

**Positive:**
- `calculate(".5")` → `0.5`; `calculate("3.14")` → `3.14` (SPEC §2.1).
- `calculate("1+2")`, `calculate("1 + 2")`, and `calculate("1\t+\t2")` all → exactly `3.0` (SPEC §2.6/§7.4).
- 99-deep nested `(...(1)...)` → `1.0` with a normal return, no stack error surfaced.
- A ~1 000-character valid expression returns its correct result in well under 10 ms of wall clock (SPEC §6).
- `calculate("1 + @ + 2")` → raises `ExpressionSyntaxError` (an `ExpressionError` subclass) whose 0-based `.position` is exactly the offset of `@` (position 4).

**Negative (must NOT happen):**
- `calculate("1 . 5")` must NOT return `1.5` — whitespace inside a number is an `ExpressionSyntaxError` (SPEC §2.6).
- A 150-deep or 10 001-char input must NOT crash the process or raise a raw stack-overflow/recursion error — the only acceptable failure is a typed `ExpressionSyntaxError` ("expression too complex", SPEC §6), NOT Python's builtin `RecursionError` or `SyntaxError`.
- No input in this charter — or any input at all — may make `calculate` return `NaN` or `±Infinity` (SPEC §7.3).
- The 1 000-char expression must NOT take anywhere near 10 ms or show super-linear slowdown when doubled in length.

## Session log (append-only)

| date | examiner | verdict | observations |
|------|----------|---------|--------------|
| 2026-07-05 | nw-user-examiner | PASS | All 7 positive oracle rows verified (decimals, whitespace invariance, 99-deep nesting, <1ms timing, error position accuracy). All 4 negative rows verified (space-in-number rejected, 150-deep raises typed error not RecursionError, >10k chars rejected gracefully, no NaN/Infinity). Timing avg 0.5ms/max 0.7ms for ~1000-char expressions (far under 10ms). Deterministic. 14 hostile inputs all handled with typed errors or correct computation. Zero crashes, zero raw Python exceptions. |
| 2026-07-05 | nw-user-examiner | PASS | Feature-end examine: all 7 positive + 4 negative oracle rows verified; cross-slice probes with power/functions/brackets/decimals at depth; resilience confirmed across all hostile inputs. |
