# ADR-005: Immutable AST (frozen dataclasses, closed union) + FP-leaning paradigm

## Status
Accepted (2026-07-05)

## Context
SPEC §5.1 requires an immutable AST evaluated repeatedly; §5.2 requires a pure, stateless component (same input → same output, no I/O). The pipeline is a pure data transformation — the natural fit is functional core with no imperative shell needed (there are no effects at all). Paradigm choice (OO strategy objects vs pure functions over data) must be pinned before DISTILL binds ATs to names.

## Decision
- **AST**: `@dataclass(frozen=True, slots=True)` nodes in `ast_nodes.py` — `NumberLiteral(value: float)`, `BinaryOp(op: str, left, right)`, `UnaryNegation(operand)`, `FunctionCall(name: str, argument)`. `Expression` is the **closed union** type alias of the four. Value equality free from dataclasses (round-trip property compares ASTs structurally).
- **Paradigm: FP-leaning.** Public surface = pure module-level functions: `tokenize`, `parse`, `evaluate`, `to_source`, `calculate`. Behavior lives in functions that pattern-match (`match`/`case`) over the closed union, with `typing.assert_never` for exhaustiveness under mypy --strict. Internal, function-local cursor state (token index, depth counter) is permitted inside `lexer.py`/`parser.py` (a per-call helper class or closure) — never module-level, never shared, never surviving the call.
- **Hexagonal framing**: driving port = the five public functions; driven ports = none (no effects). Contract shape for every component: **pure-function**; the design makes "silent write" non-representable — there is no writable dependency in scope to inject.
- **No node methods for evaluation/printing** (no `node.evaluate()`): semantics stay in `evaluator.py`/`printer.py` so adding an operation = one new module, and the node set stays closed (expression-problem trade chosen deliberately: v1 fixes the node set, varies the operations).

## Alternatives Considered
- **OO visitor / interpreter pattern** (`node.accept(visitor)` or `node.evaluate()`): idiomatic in Java-style OO; in Python it doubles the surface (visitor protocol + node methods) for a 4-node closed language, and scatters semantics across nodes. Pattern matching over a closed union is the direct expression of the same dispatch.
- **Mutable AST with builder**: no requirement mutates a node after construction; mutability would break repeat-evaluation safety (SPEC §5.1) and value-equality round-trip checks. Rejected.
- **Tuple/dict-shaped untyped AST**: zero classes, but loses mypy exhaustiveness, named access, and self-documenting node contracts. Rejected.

## Consequences
- Positive: determinism and thread-safety by construction; hypothesis generators build ASTs directly (frozen dataclasses compose trivially); mypy --strict + `assert_never` turns "forgot a node kind" into a type error; mutation testing (KPI 6) meaningful on small pure functions.
- Negative: adding a new *node kind* later touches every `match` (accepted: v1 language is fixed by SPEC §1); Object Calisthenics rule 9 relaxation invoked — AST nodes are value objects with public fields, not tell-don't-ask entities.
