# Architecture Brief

SSOT for architecture decisions. Sections are owned per architect role. First architect on this product: Morgan (solution-architect, DESIGN wave, feature `expression-parser`).

## Application Architecture

Owner: solution-architect. Feature: `expression-parser`. Spec SSOT: `/Users/andrealaforgia/dev/personal/nwave-relay-expression-parser/SPEC.md`.

### Verdict

Single pure Python package (`expression_parser`) with a three-stage pipeline (Lexer → Parser → Evaluator) behind a three-function driving port. Ports-and-adapters in degenerate form: the driving port is the public API (`parse`, `evaluate`, `calculate`); there are **zero driven ports** — no I/O, no time, no randomness, no filesystem, no network. Simplest solution that satisfies every SPEC requirement; rejected alternatives in ADR-002/ADR-005.

### Component boundaries

| Component | Module | Responsibility (single) | Contract shape |
|---|---|---|---|
| Public API facade | `src/expression_parser/__init__.py` + `api.py` | Export `parse`, `evaluate`, `calculate`, `to_source`, error classes; `calculate = evaluate(parse(s))` | pure-function |
| Errors | `src/expression_parser/errors.py` | `ExpressionError` base + `ExpressionSyntaxError(position)`, `DivisionByZeroError`, `DomainError`, `ExpressionOverflowError` | pure (data) |
| Tokens | `src/expression_parser/tokens.py` | Frozen `Token(type, lexeme, position)` + `TokenType` enum | pure (data) |
| Lexer | `src/expression_parser/lexer.py` | `tokenize(source) -> list[Token]`; 0-based positions; rejects unknown chars, unknown function names, whitespace-in-number | pure-function |
| AST | `src/expression_parser/ast_nodes.py` | Frozen dataclasses `NumberLiteral`, `BinaryOp`, `UnaryNegation`, `FunctionCall`; `Expression` closed union | pure (data) |
| Parser | `src/expression_parser/parser.py` | `parse(source) -> Expression`; recursive descent per SPEC §3 EBNF; explicit depth guard; length cap | pure-function |
| Evaluator | `src/expression_parser/evaluator.py` | `evaluate(expr) -> float`; structural pattern matching; `math.isfinite` check after every step | pure-function |
| Function registry | `src/expression_parser/functions.py` | `FUNCTIONS: Mapping[str, FunctionSpec]`; the ONLY extension point for new one-arg functions (SPEC §5.3) | pure (data + pure callables) |
| Printer | `src/expression_parser/printer.py` | `to_source(expr) -> str` canonical rendering; enables SPEC §7.3 round-trip property | pure-function |

All components are pure-function contract shape: no mutation universe, assertion mechanism = return-value equality + `pytest.raises` + hypothesis properties. No component exposes write methods; there is nothing to write.

### Pipeline

`source: str → tokenize → list[Token] → parse → Expression (immutable AST) → evaluate → float`

Parsing and evaluation are separate public steps (SPEC §5.1): validate without evaluating; evaluate a parsed AST repeatedly. `calculate` is composition only.

### Error strategy

- Base class `ExpressionError(Exception)` — one `except` catches everything the library can raise by design.
- `ExpressionSyntaxError` carries `position: int` (0-based char offset). Raised by lexer (bad char, unknown function, whitespace-in-number), parser (dangling operator, unbalanced/empty brackets, trailing garbage, empty input, "expression too complex"), and length/depth guards.
- `DivisionByZeroError`: right operand of `/` evaluates to `0.0` (checked before dividing, includes computed and negative zero).
- `DomainError`: function `domain_check` rejects the argument (e.g. `SQRT(-1)`); also `^` cases where `math.pow` raises `ValueError`.
- `ExpressionOverflowError`: any evaluation step yields a non-finite result (`math.isfinite` false) or builtin `OverflowError` from `math.pow`.
- Builtin-shadowing policy (ADR-004): public names never collide with Python builtins — `ExpressionSyntaxError` not `SyntaxError`, `ExpressionOverflowError` not `OverflowError`. SPEC's language-agnostic names map 1:1; DISTILL binds ATs to the concrete class names above.
- Invariant: `calculate` never returns NaN/±Infinity and never raises anything outside the `ExpressionError` hierarchy for any string input.

### Stack safety (NFR SPEC §6)

Earned Trust applied to the one environmental dependency this library has — the Python call stack. We do not trust `sys.setrecursionlimit`; the parser enforces its own bound: nesting-depth counter, `MAX_NESTING_DEPTH = 100` handled, depth 101+ → `ExpressionSyntaxError("expression too complex")`. Source length cap `MAX_SOURCE_LENGTH = 10_000` (longer → same error). Evaluator mirrors the depth guard (hand-built ASTs are public input via `evaluate`). Frame budget: ≤6 parser frames per nesting level × 100 = ~600 frames, safely under CPython's default 1000 limit; empirical probe = slice-06 NFR tests at exactly 100 and at 150 levels. Full analysis: ADR-002.

### Extensibility contract (SPEC §5.3)

`functions.py` holds `FunctionSpec(canonical_name, implementation, domain_check)` (frozen dataclass) and `FUNCTIONS: Mapping[str, FunctionSpec]` keyed by uppercase name. Lexer recognizes/validates names against `FUNCTIONS` (case-insensitive via ASCII `.upper()`); evaluator applies `domain_check` then `implementation`. Adding `ROUND`/`LOG` = one dict entry + tests; lexer/parser/evaluator untouched. Detail: ADR-003.

### Quality attributes (ISO 25010 priorities)

| Attribute | Strategy |
|---|---|
| Functional correctness | SPEC §4.3 worked examples + §4.2 error table as ATs; hypothesis properties (§7.3) |
| Reliability | Typed-error total function over all string inputs; depth/length guards; never NaN/inf |
| Performance | Single-pass O(n) lexer, no-backtracking O(n) recursive descent; <10ms/1k chars with wide margin; NFR test in slice-06 |
| Maintainability/testability | Pure functions, frozen data, one-module-one-responsibility, mypy --strict, mutation testing (KPI 6) |
| Portability | Zero runtime dependencies; locale-independent (own digit scanning, `.` always decimal separator) |
| Security | No `eval`/`exec`, no dynamic import, no I/O — untrusted input cannot reach an interpreter |

### Architectural enforcement

- **import-linter** layers contract: `api` → `{parser, evaluator, printer}` → `{lexer, ast_nodes, functions}` → `{tokens, errors}`; no cycles, lexer never imports parser.
- **mypy --strict**: closed `Expression` union + `assert_never` exhaustiveness in evaluator/printer.
- **ruff**: lint + format.
- CI wiring is platform-architect's (DEVOPS) scope.

### External integrations

None. No third-party services, no contract tests required. Handoff annotation to platform-architect: contract testing N/A for this feature.

### C4 diagrams

See `docs/product/architecture/c4-diagrams.md` (L1 context, L2 container, L3 component pipeline).

### ADR index

| ADR | Decision |
|---|---|
| adr-001 | Python ≥3.12, zero runtime deps, uv/pytest/pytest-bdd/hypothesis/ruff/mypy dev stack |
| adr-002 | Recursive-descent parser with explicit nesting-depth guard and length cap |
| adr-003 | Single function-registry table as the only extension point |
| adr-004 | Typed-error taxonomy under `ExpressionError`; no builtin shadowing |
| adr-005 | Immutable AST (frozen dataclasses, closed union) + FP-leaning paradigm, pure public functions |

### Component inventory (shipped)

Feature-end status at `3d1504d` (all 6 slices shipped, suite 73/73 green): **10/10 planned components shipped, none deferred** — matches the D8 decomposition 1:1.

| Module (`src/expression_parser/`) | Status |
|---|---|
| `__init__.py` (public API re-exports) | shipped |
| `api.py` (`calculate` facade) | shipped |
| `errors.py` (`ExpressionError` + 4 subclasses) | shipped |
| `tokens.py` (`Token`, `TokenType`) | shipped |
| `lexer.py` (`tokenize`) | shipped |
| `ast_nodes.py` (frozen AST + `Expression` union) | shipped |
| `parser.py` (`parse`, depth/length guards) | shipped |
| `evaluator.py` (`evaluate`) | shipped |
| `functions.py` (`FunctionSpec`, `FUNCTIONS` registry) | shipped |
| `printer.py` (`to_source`) | shipped |

Plus `py.typed` marker (PEP 561 typed package).
