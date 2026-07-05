# ADR-003: Single function-registry table as the only extension point

## Status
Accepted (2026-07-05)

## Context
SPEC §5.3: functions live in a single name → (arity, implementation, domain check) table used by both name recognition and evaluation; adding `ROUND`/`LOG` must touch only that table plus tests. SPEC §2.5: names case-insensitive; arity fixed at 1 in v1. KPI 5 demonstrates the one-line change in DELIVER. Failure kinds differ: unknown name = `ExpressionSyntaxError` with position (parse-time); bad argument = `DomainError` (eval-time).

## Decision
`src/expression_parser/functions.py` owns:
- `FunctionSpec` — frozen dataclass: `canonical_name: str`, `implementation: Callable[[float], float]`, `domain_check: Callable[[float], str | None]` (returns rejection message or `None`; arity is implicitly 1 by signature — no arity field until a v2 need exists).
- `FUNCTIONS: Mapping[str, FunctionSpec]` — keyed by canonical UPPERCASE name; v1 rows: `SQRT` (domain_check rejects negatives), `ABS`, `CEIL`, `FLOOR` (via `math.sqrt/fabs/ceil/floor`, ceil/floor wrapped to return `float`).
- Case-insensitivity: lookup via ASCII `str.upper()` at the lexer boundary — deterministic, locale-independent (SPEC §6).

Consumers: **lexer** validates scanned identifiers against `FUNCTIONS` keys and raises `ExpressionSyntaxError` at the identifier's start position for unknown names; **evaluator** looks up the spec, runs `domain_check` (failure → `DomainError`), then `implementation` (result still passes the isfinite check, ADR-004/005). Parser never inspects names — it only shapes `FunctionCall(name, argument)`.

## Alternatives Considered
- **Enum of functions + match in evaluator**: type-safe but adding a function touches enum + lexer + evaluator = three sites; violates SPEC §5.3 verbatim.
- **Subclass-per-function (OO strategy pattern)**: 4 trivial classes + registration boilerplate for zero polymorphic behavior beyond two callables; a frozen dataclass row is the same power at 1/5 the surface.
- **Decorator-based auto-registration (`@register("SQRT")`)**: hides the table, makes the "one visible line" claim less inspectable, adds import-order sensitivity. Rejected for a 4-row v1.

## Consequences
- Positive: KPI 5 satisfied mechanically — new function = one `FUNCTIONS` entry + tests; single source of truth shared by lexer and evaluator; unknown-name errors get exact positions because validation happens where the position is known.
- Negative: registry is module-level shared immutable data — lexer and evaluator both depend on `functions.py` (accepted; enforced acyclic by import-linter). Multi-arity support deferred; adding it later extends `FunctionSpec`, not the pipeline.
