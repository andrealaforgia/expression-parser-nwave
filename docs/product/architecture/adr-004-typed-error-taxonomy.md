# ADR-004: Typed-error taxonomy under `ExpressionError`; no builtin shadowing

## Status
Accepted (2026-07-05)

## Context
SPEC §4.2 names four error classes language-agnostically: `SyntaxError`, `DivisionByZero`, `DomainError`, `OverflowError`. In Python, `SyntaxError` and `OverflowError` are builtins. Exporting same-named classes would shadow builtins in consumer namespaces (`from expression_parser import OverflowError`) and create `except`-clause ambiguity — a direct violation of the persona's "distinguish failure kinds programmatically" goal. Parse errors must carry a 0-based position; consumers need one catch-all for "anything this library raises".

## Decision
All errors inherit from one base; public names never collide with builtins:

| SPEC §4.2 name | Concrete class | Extra payload |
|---|---|---|
| (base) | `ExpressionError(Exception)` | `message: str` |
| `SyntaxError` | `ExpressionSyntaxError(ExpressionError)` | `position: int` (0-based char offset) |
| `DivisionByZero` | `DivisionByZeroError(ExpressionError)` | — |
| `DomainError` | `DomainError(ExpressionError)` | — |
| `OverflowError` | `ExpressionOverflowError(ExpressionError)` | — |

Prefix applied only where a builtin clash exists (PEP 8 `Error` suffix everywhere). No subclassing of builtin `SyntaxError`/`OverflowError` — their builtin semantics (1-based `offset`, arithmetic context) would leak wrong contracts. DISTILL binds ATs to these concrete names; this table is the SPEC-name → class-name mapping SSOT.

Evaluation-error production rules: `/` with right operand `== 0.0` → `DivisionByZeroError` (checked before dividing). Every step's result checked with `math.isfinite` → `ExpressionOverflowError` on failure. `^` via `math.pow` with translation `{ValueError → DomainError, OverflowError → ExpressionOverflowError}`; `0^0 = 1.0` (math.pow native). `domain_check` rejection → `DomainError`.

## Alternatives Considered
- **Shadow the builtins** (`class SyntaxError(...)` exported): matches SPEC text literally but breaks `except SyntaxError` expectations in any consumer module that imports it; silent-misuse trap. Rejected.
- **Subclass builtins** (`class ExpressionSyntaxError(SyntaxError)`): inherits `msg/filename/lineno/offset` machinery with 1-based conventions conflicting with SPEC's 0-based position; consumers catching builtin `SyntaxError` for other reasons would swallow ours. Rejected.
- **Single error class with a `kind` enum**: one class, four kinds — programmatic distinction via attribute not type; loses idiomatic `except DomainError:` handling. Rejected.

## Consequences
- Positive: `except ExpressionError` = total catch for library failures; per-kind handling idiomatic; zero builtin interference; position contract explicit and 0-based everywhere.
- Negative: class names deviate from SPEC's language-agnostic labels — mitigated by the mapping table above (referenced from feature-delta so acceptance-designer binds correctly).
