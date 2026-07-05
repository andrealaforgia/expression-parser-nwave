# ADR-002: Recursive-descent parser with explicit nesting-depth guard and length cap

## Status
Accepted (2026-07-05)

## Context
SPEC §3 gives a 7-production EBNF already factored for recursive descent (the `unary`/`power` split encodes the `-2^2` precedence contract). SPEC §5.1 names recursive descent. SPEC §6: 10 000 chars / 100 nesting levels must be handled with no stack overflow; beyond that, `SyntaxError("expression too complex")` is acceptable. CPython default recursion limit ≈1000 frames; `sys.setrecursionlimit` does not protect against C-stack exhaustion and mutates interpreter-global state (forbidden for a pure library).

## Decision
Recursive-descent parser, one function per grammar production, single token of lookahead, no backtracking (O(n)). Stack safety by **owning the bound instead of trusting the interpreter** (Earned Trust):
- `MAX_SOURCE_LENGTH = 10_000`: longer input → `ExpressionSyntaxError("expression too complex")` before lexing.
- `MAX_NESTING_DEPTH = 100`: parser threads a depth counter incremented on each recursive entry into `expression` via bracket/function-argument grouping and unary chains; depth 100 handled, 101+ → `ExpressionSyntaxError("expression too complex", position)`.
- Frame budget: ≤6 parser frames per level (`expression→term→unary→power→primary→(`) × 100 levels ≈ 600 frames + test-harness overhead — safe margin under the 1000-frame default. Never calls `sys.setrecursionlimit`.
- Evaluator mirrors the guard (public `evaluate` accepts hand-built ASTs of arbitrary depth).
- Empirical probe (the design does not assume this analysis is right): slice-06 NFR tests exercise exactly 100 levels (must succeed) and 150 levels (must raise the typed error, not crash) — run in CI, under pytest's extra frames, the worst realistic environment.

## Alternatives Considered
- **Pratt / precedence-climbing parser**: equally correct, collapses grammar levels into a loop (fewer frames). Rejected: SPEC §3's shape maps 1:1 onto plain recursive descent, and the Slice Plan (slice-02..04) decomposes along the EBNF levels; Pratt trades slice-traceability for a frame headroom we do not need.
- **Iterative shunting-yard to RPN**: no recursion at all, but produces a flat form, not the immutable AST SPEC §5.1 requires; grafting AST construction onto it re-adds a stack manually with worse readability.
- **Parser generator (Lark/ANTLR)**: runtime dependency, generated-code opacity, overkill for 7 productions (rejected in ADR-001).
- **Raise `sys.setrecursionlimit`**: global mutation from a pure library; hides rather than bounds the risk; can still hard-crash the C stack. Rejected outright.

## Consequences
- Positive: parser code mirrors the EBNF line-for-line (reviewable against SPEC §3); O(n) guarantees the no-super-linear NFR; complexity failures are typed errors with positions, never crashes.
- Negative: two magic constants to maintain (named, in one module); depth counting must be threaded through the recursive functions — a small, mechanical cost verified by the 100/150-level ATs.
