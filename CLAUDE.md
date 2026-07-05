# Project: expression-parser

Pure, stateless Python (>=3.12) expression-evaluation library. Zero runtime dependencies (stdlib only). Toolchain: uv, pytest, pytest-bdd, hypothesis, ruff, mypy --strict, import-linter. Spec SSOT: `/Users/andrealaforgia/dev/personal/nwave-relay-expression-parser/SPEC.md`.

## Mutation Testing

- Strategy: **per-feature** (project <50k LOC, 1-day slice cadence — 5-15 min per delivery).
- Tool: **mutmut** (pure-Python, zero-dependency target).
- Target: `src/expression_parser/`.
- Gate: kill-rate **>=80%** per nWave standard; surviving-mutant rate at or near 0 on `parser.py` and `evaluator.py` (KPI 6).
- Runs as CI pipeline stage 7 on every push to `main` and every PR.

## Development Paradigm

FP-leaning: pure public functions over immutable data. AST nodes are `@dataclass(frozen=True, slots=True)` with a closed `Expression` union; evaluator/printer dispatch via `match` + `assert_never`. Per-call internal cursor state allowed inside lexer/parser, never shared or module-level. See `docs/product/architecture/adr-005-immutable-ast-fp-leaning-paradigm.md`.
