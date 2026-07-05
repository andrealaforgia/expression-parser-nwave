# Feature Delta: expression-parser

Source spec (SSOT): `/Users/andrealaforgia/dev/personal/nwave-relay-expression-parser/SPEC.md` (Draft v0.1, 2026-07-05).

## Wave: DISCUSS / [REF] Persona

`application-developer` — see `docs/product/personas/application-developer.yaml`. Developer embedding a formula-evaluation capability in their application; consumes the library through the public API `parse` / `evaluate` / `calculate`. No UI, no screens — the observable surface is the API driven from a script/REPL.

## Wave: DISCUSS / [REF] JTBD

`job-embed-safe-formula-evaluation` (see `docs/product/jobs.yaml`): When I need to let users enter arithmetic formulas as text, I want a safe, deterministic parse/evaluate component with typed errors, so I can embed calculation without eval() risks.

## Wave: DISCUSS / [REF] Locked Decisions

| ID | Decision |
|----|----------|
| D1 | Feature type: Backend — pure, stateless library with developer-facing API (`parse`, `evaluate`, `calculate`). No UI. |
| D2 | Walking skeleton: greenfield — one `@walking-skeleton` slice, thinnest end-to-end (single number literal through lexer → parser → evaluator). |
| D3 | UX research depth: lightweight — developer library; no fabricated UX journey, emotional arc, or story-map ceremony. Slice Plan + Expectation Charters carry the content. |
| D4 | JTBD: lean — one primary job (`job-embed-safe-formula-evaluation`), one persona (`application-developer`). |
| D5 | Workflow mode: `atdd_pure` — Slice Plan is the decomposition + value SSOT; per-slice ATs authored in DISTILL by acceptance-designer. No PO-authored UAT scenarios or AC. |
| D6 | Density: lean — Tier-1 [REF] sections only. |

## Wave: DISCUSS / [REF] Scope Assessment

**Verdict: PASS — right-sized (0 of 5 oversized signals fired).**

| Signal (ESC-1 closed list) | Threshold | Observed | Fired |
|---|---|---|---|
| User stories / slices | >10 | 6 slices | No |
| Bounded contexts / modules | >3 | 1 (expression language: lexer → parser → evaluator, single library) | No |
| Walking-skeleton integration points | >5 | 3 internal stages, 0 external systems | No |
| Estimated effort | >2 weeks | ~6 days (6 slices × ≤1 day) | No |
| Independent user outcomes shippable separately | multiple | 1 (safe formula evaluation) | No |

## Wave: DISCUSS / [REF] Slice Plan

| Slice | Value statement | Status | Annotation | Justification |
|-------|-----------------|--------|------------|---------------|
| slice-01 | Developer passes a plain number string to `calculate` and gets the exact double back; empty or garbage input raises `SyntaxError` with a 0-based position — proving the full lexer → parser → evaluator pipeline works end-to-end | shipped | @walking-skeleton | First end-to-end vertical through all three pipeline stages; thin value accepted; every later slice extends this proven spine |
| slice-02 | Developer computes everyday `+ - * /` formulas and gets textbook answers — precedence (`1 + 2 * 3` = 7) and left-associativity (`10 - 2 - 3` = 5) hold; `1 / 0` raises `DivisionByZero`, never Infinity | shipped | | Ordered second: keystone abstraction — precedence-climbing grammar (expression/term levels) that slices 3-5 hook into; highest everyday value |
| slice-03 | Developer controls evaluation order with brackets (`(1 + 2) * 3` = 9) and negates any value including `--3` = 3; unary plus and empty brackets `()` are rejected as `SyntaxError` | shipped | | Ordered third: extends the grammar with `primary`/`unary` levels that slice-04 (power) and slice-05 (function-call brackets) depend on |
| slice-04 | Developer raises powers with predictable results — right-associativity (`2 ^ 3 ^ 2` = 512), `-2 ^ 2` = -4, `2 ^ -3` = 0.125, `0 ^ 0` = 1; a non-finite result (`10 ^ 1000`) raises `OverflowError`, never inf | shipped | | Ordered fourth: requires unary negation from slice-03 to express the `-2^2` vs `2^-3` precedence contract; completes the operator set |
| slice-05 | Developer calls `SQRT`/`ABS`/`CEIL`/`FLOOR` in any letter case and composes them (`SQRT(ABS(-16))` = 4); `SQRT(-1)` raises `DomainError`, unknown names raise `SyntaxError`; adding a new one-arg function is a one-line registry change | shipped | | Ordered fifth: reuses bracket grouping from slice-03 for argument syntax; introduces the extensibility registry once the core grammar is stable |
| slice-06 | Developer feeds decimals and leading-dot literals, any whitespace variant, and inputs up to 10 000 chars / 100 nesting levels — getting identical results or position-accurate typed errors in well under 10 ms per 1 000 chars, never a crash or stack overflow | shipped | | Ordered last: hardening across the complete language; NFR limits and position accuracy are only meaningful once all constructs from slices 1-5 exist |

Structural check required before handoff: `des validate-feature-delta --require-slice-plan --format=json docs/feature/expression-parser/feature-delta.md` → verdict `accepted`.

## Wave: DISCUSS / [REF] Outcome KPIs

Library feature — KPIs are conformance and quality rates observable at DELIVER, not usage analytics.

| # | Who | Does What | By How Much | Baseline | Measured By | Type |
|---|-----|-----------|-------------|----------|-------------|------|
| 1 | Developer | Gets the exact SPEC §4.3 result for every worked example (9/9) | 100% exact match | 0 (greenfield) | AT suite over §4.3 table | Leading |
| 2 | Developer | Receives the correct typed error class for every SPEC §4.2 error case, with correct 0-based position on parse errors | 100% of §4.2 rows | 0 | AT suite over §4.2 table + position assertions | Leading |
| 3 | Developer | Never observes `NaN`/`±Infinity`/silent wrong value from `calculate` | 0 occurrences across property-based runs (SPEC §7.3) | n/a | Property-based tests (finite-or-typed-error invariant, round-trip, `ABS(x) >= 0`, `FLOOR(x) <= x <= CEIL(x)`) | Leading |
| 4 | Developer | Evaluates a 1 000-char expression | < 10 ms; 10k chars / 100 nesting levels handled without stack overflow | n/a | Performance/limit tests (SPEC §6) | Leading (guardrail) |
| 5 | Maintainer | Adds a new one-arg function (e.g. `ROUND`) | 1-line registry change + tests, no lexer/parser/evaluator edits | n/a | Extensibility demonstration in DELIVER (SPEC §5.3) | Leading |
| 6 | Maintainer | Trusts the test suite | Mutation-resilient: surviving-mutant rate at or near 0 on core evaluator/parser modules | n/a | Mutation testing run in DELIVER | Leading (guardrail) |

## Wave: DISCUSS / [REF] Definition of Done

- All 6 slices `shipped` in the Slice Plan, each behind green per-slice ATs authored in DISTILL.
- KPI 1-2: 100% of SPEC §4.3 worked examples and §4.2 error cases pass exactly.
- KPI 3: property-based invariants (SPEC §7.3) hold — no NaN/Infinity ever returned.
- KPI 4: NFR tests green — <10 ms/1k chars, 10k chars/100 depth without stack overflow (SPEC §6).
- KPI 5: one-line function extensibility demonstrated (SPEC §5.3).
- Whitespace variants evaluate identically; function names accepted in any case (SPEC §7.4-7.5).
- `parse`/`evaluate`/`calculate` public API pure and stateless — same input, same output, no I/O.
- All expectation charters under `docs/product/expectations/expression-parser/` examined with PASS verdicts.

## Wave: DISCUSS / [REF] Out of Scope

Per SPEC §1 (v1 exclusions): variables | user-defined functions | multi-argument functions | comparison/boolean operators | string values | scientific notation, thousands separators, hex/octal/binary literals | locale-sensitive decimal separators.

## Wave: DISCUSS / [REF] Walking Skeleton Strategy

slice-01 drives one number literal (`calculate("42")` → 42.0) through all three pipeline stages — Lexer emits a NUMBER token with position, Parser builds a `NumberLiteral` AST node, Evaluator returns the double — plus the error spine (`SyntaxError` with position on empty/garbage input). This proves the pipeline contract, the typed-error channel, and the public API shape before any operator exists. Slices 2-6 only widen the grammar and semantics on this spine; no later slice introduces a new pipeline stage.

## Wave: DISCUSS / [REF] Pre-requisites

None — greenfield. No upstream dependencies, no existing code, no external services.

## Wave: DESIGN / [REF] Design Decisions (DDD)

Numbering continues from DISCUSS D1-D6. Mode: propose (fast-forward). Detail lives in `docs/product/architecture/` (brief + ADR-001..005).

| ID | Verdict | Decision |
|----|---------|----------|
| D7 | ACCEPTED | Python ≥3.12, zero runtime dependencies (stdlib only). Dev stack: uv, pytest, pytest-bdd, hypothesis, ruff, mypy --strict, import-linter. ADR-001. |
| D8 | ACCEPTED | src/ layout: package `src/expression_parser/` with `__init__.py`, `api.py`, `errors.py`, `tokens.py`, `lexer.py`, `ast_nodes.py`, `parser.py`, `evaluator.py`, `functions.py`, `printer.py`. AST module named `ast_nodes.py` (never `ast.py` — zero stdlib-shadow ambiguity for tooling). |
| D9 | ACCEPTED | Hexagonal degenerate form: driving port = public functions `parse`/`evaluate`/`calculate` (+`to_source`); driven ports = NONE (no I/O, time, randomness, filesystem). Nothing external to probe except the interpreter call stack — owned via D14, empirically probed by slice-06 NFR tests. |
| D10 | ACCEPTED | Immutable AST: `@dataclass(frozen=True, slots=True)` nodes `NumberLiteral`, `BinaryOp`, `UnaryNegation`, `FunctionCall`; `Expression` = closed union; evaluator/printer dispatch via `match` + `assert_never` exhaustiveness. ADR-005. |
| D11 | ACCEPTED | Paradigm: FP-leaning — pure public functions over frozen data; per-call internal cursor state allowed inside lexer/parser, never shared/module-level. Contract shape of every component: pure-function. ADR-005. |
| D12 | ACCEPTED | Error taxonomy: base `ExpressionError`; `ExpressionSyntaxError(position: int, 0-based)`, `DivisionByZeroError`, `DomainError`, `ExpressionOverflowError`. No builtin shadowing, no builtin subclassing. SPEC-name mapping table in ADR-004 — ATs bind to these concrete names. |
| D13 | ACCEPTED | Function registry: `functions.py` with frozen `FunctionSpec(canonical_name, implementation, domain_check)` and `FUNCTIONS: Mapping[str, FunctionSpec]` keyed UPPERCASE; ASCII `.upper()` lookup (case-insensitive, locale-free). Lexer validates names (position-accurate unknown-name errors); evaluator applies domain_check + impl; parser name-agnostic. New function = 1 dict entry. ADR-003. |
| D14 | ACCEPTED | Stack safety owned, not delegated: `MAX_SOURCE_LENGTH = 10_000` and `MAX_NESTING_DEPTH = 100` (handled inclusive; beyond → `ExpressionSyntaxError("expression too complex")`). Never touch `sys.setrecursionlimit`. Evaluator mirrors the depth guard (hand-built ASTs). Frame budget ~600/1000 analyzed in ADR-002; probed at 100 and 150 levels in slice-06. |
| D15 | ACCEPTED | Overflow policy: `math.isfinite` check after EVERY evaluation step → `ExpressionOverflowError`; `/` right operand `== 0.0` pre-checked → `DivisionByZeroError`; `^` via `math.pow` translating `{ValueError → DomainError, OverflowError → ExpressionOverflowError}`; `0^0 = 1.0`. `calculate` is total over str: finite float XOR typed `ExpressionError`. |
| D16 | ACCEPTED | Round-trip enabler: `printer.py::to_source(expr) -> str` public — SPEC §7.3 pretty-print→re-parse property needs a rendering function; without it the AC is untestable. |
| D17 | ACCEPTED | Architecture enforcement: import-linter layers contract (`api` → `{parser, evaluator, printer}` → `{lexer, ast_nodes, functions}` → `{tokens, errors}`), mypy --strict, ruff. CI wiring owned by DEVOPS. |
| D18 | ACCEPTED | Recursive-descent parser, one function per SPEC §3 production, single lookahead, no backtracking (O(n)). Pratt/shunting-yard/parser-generators rejected. ADR-002. |

## Wave: DESIGN / [REF] Component Decomposition

| Component | Path | Change type |
|---|---|---|
| Public API re-exports (`__all__`) | `src/expression_parser/__init__.py` | create |
| `calculate` facade (`api.py::calculate`) | `src/expression_parser/api.py` | create |
| Error taxonomy (`ExpressionError` + 4 subclasses) | `src/expression_parser/errors.py` | create |
| `Token`, `TokenType` (frozen) | `src/expression_parser/tokens.py` | create |
| Lexer (`tokenize(source) -> list[Token]`) | `src/expression_parser/lexer.py` | create |
| AST nodes + `Expression` union | `src/expression_parser/ast_nodes.py` | create |
| Parser (`parse(source) -> Expression`, depth/length guards) | `src/expression_parser/parser.py` | create |
| Evaluator (`evaluate(expr) -> float`) | `src/expression_parser/evaluator.py` | create |
| Function registry (`FunctionSpec`, `FUNCTIONS`) | `src/expression_parser/functions.py` | create |
| Printer (`to_source(expr) -> str`) | `src/expression_parser/printer.py` | create |
| Packaging (`pyproject.toml`, src layout, uv) | `pyproject.toml` | create (shared with DEVOPS) |

Slice → component mapping: slice-01 touches all pipeline modules thinly (walking skeleton); slices 02-05 widen lexer/parser/evaluator (+`functions.py` in slice-05); slice-06 hardens guards, printer round-trip, NFR tests. No new pipeline stage after slice-01.

## Wave: DESIGN / [REF] Driving Ports

| Port (public API) | Signature | Raises |
|---|---|---|
| `expression_parser.parse` | `parse(source: str) -> Expression` | `ExpressionSyntaxError` |
| `expression_parser.evaluate` | `evaluate(expr: Expression) -> float` | `DivisionByZeroError`, `DomainError`, `ExpressionOverflowError`, `ExpressionSyntaxError` (depth guard on hand-built ASTs) |
| `expression_parser.calculate` | `calculate(source: str) -> float` | union of the above |
| `expression_parser.to_source` | `to_source(expr: Expression) -> str` | — (total over valid `Expression`) |

Read-only by construction — no port exposes any write/mutation method (contract shape: pure-function, all components).

## Wave: DESIGN / [REF] Driven Ports and Adapters

**None.** Pure stateless library: no filesystem, network, clock, randomness, subprocess, or vendor SDK. Consequently no adapter `probe()` methods and no startup health protocol apply — the sole environmental dependency is the CPython call stack, owned by the D14 depth/length guards and empirically probed by slice-06 NFR tests (Earned Trust discharged at test time, in CI, the worst realistic frame environment). External integrations: none → contract testing N/A (annotation for platform-architect).

## Wave: DESIGN / [REF] Technology Choices

| Tool | Pin | License | Role |
|---|---|---|---|
| Python | ≥3.12 | PSF | runtime; IEEE-754 floats, `match`, frozen+slots dataclasses |
| runtime deps | **zero** | — | stdlib only: `math`, `dataclasses`, `enum`, `typing` |
| uv | ≥0.7 | MIT/Apache-2.0 | env + packaging |
| pytest | ≥8.3 | MIT | test runner |
| pytest-bdd | ≥8.1 | MIT | Gherkin ATs (DISTILL, atdd_pure) |
| hypothesis | ≥6.130 | MPL-2.0 | property-based tests (SPEC §7.3) |
| ruff | ≥0.11 | MIT | lint + format |
| mypy | ≥1.15 (--strict) | MIT | types; `assert_never` exhaustiveness |
| import-linter | ≥2.3 | BSD-2 | layer enforcement (D17) |

## Wave: DESIGN / [REF] Decisions Table

| ID | Decision → Artifact | Status |
|---|---|---|
| D7 | ADR-001 (`docs/product/architecture/adr-001-python-zero-dependency-stack.md`) | accepted |
| D14, D18 | ADR-002 (`adr-002-recursive-descent-parser-depth-guard.md`) | accepted |
| D13 | ADR-003 (`adr-003-function-registry-extensibility.md`) | accepted |
| D12, D15 | ADR-004 (`adr-004-typed-error-taxonomy.md`) | accepted |
| D10, D11, D16 | ADR-005 (`adr-005-immutable-ast-fp-leaning-paradigm.md`) | accepted |
| D8, D9, D17 | brief (`docs/product/architecture/brief.md` `## Application Architecture`) + C4 (`c4-diagrams.md`) | accepted |
| — | Component manifest (`docs/feature/expression-parser/design/component-manifest.yaml`) | written; nWave schema validator not vendored in this workspace — greenfield sut symbols bind to designed paths, grep-findable once slice-01 lands |

## Wave: DESIGN / [REF] Open Questions (deferred)

| # | Question | Owner |
|---|---|---|
| 1 | `0 ^ -1`: `math.pow(0.0, -1.0)` raises `ValueError` → maps to `DomainError` under D15; mathematically it is an infinite result (arguably overflow). Pin the expected class in an AT. | DISTILL |
| 2 | Evaluator depth-guard error on hand-built deep ASTs uses `ExpressionSyntaxError` with `position=0` (taxonomy kept closed at 4 classes). Decide whether an AT covers hand-built ASTs or only parse-produced ones. | DISTILL |
| 3 | `to_source` canonical form (spacing, bracket minimality) — any unambiguous rendering satisfying the round-trip property is acceptable; pin the exact form when authoring the PBT. | DISTILL |
| 4 | Exact dev-tool patch pins + CI matrix (single OS vs matrix), mutation-testing tool selection (mutmut vs cosmic-ray) for KPI 6. | DEVOPS/DELIVER |
| 5 | Performance measurement harness for <10ms/1k chars (pytest-benchmark vs plain perf assertion with margin). | DISTILL/DELIVER |

## Wave: DEVOPS / [REF] Environment Matrix

Machine-parseable SSOT: `docs/feature/expression-parser/environments.yaml`. Library — two environments only, byte-identical commands in both (no drift possible).

| Env | OS | Python | Env manager | Invocation | Purpose |
|---|---|---|---|---|---|
| local-dev | macOS / any | ≥3.12 | uv-managed venv | `uv run pytest` (+ `uv run ruff check .`, `uv run mypy --strict src`, `uv run lint-imports`) | slice development, pre-push gate |
| ci | ubuntu-latest (GitHub Actions) | ≥3.12 (uv-pinned) | uv | same commands, verbatim | merge gate + release artifact build |

No staging/production environments — deployment target is NONE (D-DEVOPS-1); consumers install the wheel.

## Wave: DEVOPS / [REF] CI/CD Pipeline Outline

Platform: GitHub Actions (D-DEVOPS-3). Spec-only here; DELIVER materializes `.github/workflows/` after git init. Trigger: every push to `main` + every PR (trunk-based, D-DEVOPS-8). Every stage is a hard gate — any red = pipeline FAIL, no warnings-as-debt.

| # | Stage | Command | Gate (KPI ref) |
|---|---|---|---|
| 1 | lint | `uv run ruff check . && uv run ruff format --check .` | zero violations |
| 2 | typecheck | `uv run mypy --strict src` | zero errors (D17) |
| 3 | import-linter | `uv run lint-imports` | layers contract holds (D17) |
| 4 | unit/property tests | `uv run pytest tests/unit tests/property` | all green; hypothesis invariants (KPI 3) |
| 5 | acceptance tests | `uv run pytest tests/acceptance` | all pytest-bdd ATs green (KPI 1, 2) |
| 6 | benchmark budget | `uv run pytest tests/nfr` | <10ms/1k chars, 10k-chars/100-depth no crash (KPI 4) |
| 7 | mutation (per-feature) | `uv run mutmut run` + report | kill-rate ≥80%, ~0 survivors on parser/evaluator (KPI 6) |
| 8 | build wheel + SBOM | `uv build` + CycloneDX SBOM | wheel builds; zero runtime deps verified in metadata; SBOM attached |

**Timing SLAs and parallelization** (review condition, required before DELIVER): total merge-gate SLA **<5 min wall-clock**.

| Stage | SLA | Scheduling |
|---|---|---|
| 1 lint | <30s | parallel job (with 2, 3) |
| 2 typecheck | <60s | parallel job (with 1, 3) |
| 3 import-linter | <30s | parallel job (with 1, 2) |
| 4 unit/property | <3m (hypothesis budget) | sequential, after 1–3 pass |
| 5 acceptance | <1m | sequential, after 4 |
| 6 benchmark | <30s | sequential, after 5 |
| 7 mutation | <5m | parallel job alongside 5–6, after 4 |
| 8 build wheel + SBOM | <30s | last, after all gates green |

Stage 7 decision: mutation stays **merge-blocking** (KPI 6 is a hard gate, never downgraded to preview). Per-feature scope on ~10 small pure modules keeps it inside 5m; if it ever breaches, corrective action = scope mutmut to the feature diff, not un-gate it. Running it parallel to 5–6 keeps critical-path wall-clock ≈ max(4+5+6, 4+7) < 5 min total. Any SLA breach = pipeline health issue, tracked and fixed.

**Stage 8 SBOM + signing** (review condition, before first public release — documented deferral, not blocking DELIVER): generate **CycloneDX SBOM** from `pyproject.toml` + `uv.lock`, attach to the release artifact alongside wheel + sdist. Artifact **signing deferred** until first public release (internal artifact until then); revisit at the `v1.0.0` release gate.

Local mirror (shift-left): pre-push runs stages 1–5 via the same `uv run` commands — identical toolchain, no local/CI divergence. Stages 6–7 CI-only (timing stability + duration).

## Wave: DEVOPS / [REF] Monitoring Contracts

Runtime telemetry: none (see Observability Stack). Every DISCUSS outcome KPI is witnessed by a CI instrument; alert channel = CI failure. Machine-parseable SSOT: `docs/product/kpi-contracts.yaml`.

| KPI | Outcome | CI instrument (witnessing signal) | Threshold | Alert |
|---|---|---|---|---|
| 1 | SPEC §4.3 worked examples exact | Stage 5 — pytest-bdd AT suite over §4.3 table | 9/9 exact match (100%) | CI FAIL |
| 2 | SPEC §4.2 typed errors + 0-based positions | Stage 5 — pytest-bdd AT suite over §4.2 table + position assertions | 100% of rows | CI FAIL |
| 3 | Never NaN/±Infinity/silent wrong value | Stage 4 — hypothesis property runs (finite-or-typed-error, round-trip via `to_source`, `ABS(x) >= 0`, `FLOOR <= x <= CEIL`) | 0 counterexamples | CI FAIL |
| 4 | <10ms per 1k chars; 10k chars/100 depth no overflow | Stage 6 — time-budget/benchmark tests + limit probes at depth 100 and 150 (SPEC §6) | budget met, no crash | CI FAIL |
| 5 | New one-arg function = 1-line registry change | DELIVER extensibility demonstration (SPEC §5.3): add `ROUND` entry + tests, diff shows `functions.py` only | 1 dict entry, zero lexer/parser/evaluator edits | review gate FAIL |
| 6 | Mutation-resilient test suite | Stage 7 — mutmut report on `src/expression_parser/` | kill-rate ≥80% overall; survivors ~0 on `parser.py`/`evaluator.py` | CI FAIL |

Gate-OUT completeness: 6/6 KPIs mapped to a concrete witnessing instrument — no un-witnessed KPI escapes.

## Wave: DEVOPS / [REF] Deployment Strategy

**Degenerate case — justified.** Deployment target is NONE (D-DEVOPS-1/6): the deliverable is a semantic-versioned wheel built by `uv build`, not a running service. Canary/blue-green/rolling presuppose traffic to shift; a library has none — selecting any of them would be infrastructure theater. Simplest-first: two "simpler alternatives" trivially collapse (no service → no orchestrator, no runtime env).

| Concern | Mechanism |
|---|---|
| Release artifact | wheel + sdist via `uv build` on tagged `main` commit |
| Versioning | SemVer in `pyproject.toml`; git tag `vX.Y.Z` |
| Rollback | consumer version pinning — pin previous version (`expression-parser==X.Y.(Z-1)`); previous wheels remain available immutably. Rollback-first satisfied: the procedure exists before any release and is trivially tested (install prior version). |
| Promotion | none — single artifact, no environment ladder |

## Wave: DEVOPS / [REF] Mutation Testing Strategy

Decision 9 (locked): **per-feature**, tool **mutmut**. Rationale: ~10 pure-Python modules, zero deps, 6-day cadence → well under 50k LOC → per-feature strategy (5–15 min per delivery) per Core Principle 9. Pure functions over frozen data = ideal mutmut target (deterministic, fast test suite). Target: `src/expression_parser/`; kill-rate ≥80% per nWave standard, survivors at or near 0 on `parser.py`/`evaluator.py` (KPI 6). Runs as CI stage 7 on every push/PR. Persisted to project `CLAUDE.md` `## Mutation Testing`.

## Wave: DEVOPS / [REF] Observability Stack

**None at runtime — by design, not omission.** SPEC §5.2 mandates a pure, stateless, no-I/O library (D9: zero driven ports); any logger, metric emitter, or tracer is I/O and would violate the design and break determinism. All observability shifts left into CI: the KPI-to-CI-instrument table above IS the observability design for this feature. Consumers own telemetry at their integration boundary if they want it (catch `ExpressionError`, time `calculate` calls) — outside this library's contract. Recorded as a positive design decision, machine-distinguishable from "forgot monitoring".

## Wave: DEVOPS / [REF] Branching Strategy

Trunk-based development (D-DEVOPS-8).

| Rule | Value |
|---|---|
| Trunk | `main`, always releasable |
| Branches | short-lived (≤1 day, matches 1-day slices); merged via PR |
| CI trigger | every push to `main` + every PR |
| Merge gate | all 8 pipeline stages green |
| Release | git tag `vX.Y.Z` on `main` → build wheel |
| Repo state | not yet a git repo — `git init` + branch protection happen in DELIVER; this spec binds DELIVER |

## Wave: DEVOPS / [REF] Coexistence Matrix

| Pair | Interaction | Verdict |
|---|---|---|
| uv-managed venv ↔ system Python | uv creates isolated `.venv`; never touches system site-packages; interpreter resolved/downloaded by uv | isolated, no conflict |
| `expression_parser` package ↔ nWave `des` tooling | disjoint namespaces — feature code under `src/expression_parser/` imports stdlib only (F-D-09: no `src/des/**`, no `scripts.*`/`tests.*` roots); `des` validators read `docs/**` only | no overlap |
| dev toolchain (pytest/ruff/mypy/mutmut) ↔ runtime deps | dev-only dependency group in `pyproject.toml`; wheel ships with **zero** runtime deps (ADR-001) | strict separation, verified at stage 8 |
| local-dev ↔ ci commands | byte-identical `uv run …` invocations | zero drift |

## Wave: DEVOPS / [REF] Pre-requisites

DESIGN constraints the platform must satisfy (binding on the CI pipeline and packaging):

| # | Constraint | Source | Platform obligation |
|---|---|---|---|
| 1 | Python ≥3.12 | D7 / ADR-001 | `requires-python = ">=3.12"`; CI runs ≥3.12 via uv |
| 2 | Zero runtime dependencies | D7 / ADR-001 | wheel metadata has no `dependencies`; stage 8 verifies |
| 3 | mypy --strict clean | D17 | stage 2 hard gate |
| 4 | import-linter layers: `api` → `{parser, evaluator, printer}` → `{lexer, ast_nodes, functions}` → `{tokens, errors}` | D17 | stage 3 hard gate |
| 5 | Determinism (no I/O/time/randomness) | D9 / SPEC §5.2 | no runtime telemetry injected by platform; CI is the sole measurement plane |

## Reuse Analysis

Existing-system analysis: workspace has no `src/` directory and no prior features (verified by directory listing; nothing indexable for the code-fact port — definitive, not noisy). F-D-09 scope note: no `src/des/**` modules are created; all new modules import stdlib only (`math`, `dataclasses`, `enum`, `typing`) — no `scripts.*`/`tests.*` roots anywhere.

| Existing Component | File | Overlap | Decision | Justification |
|---|---|---|---|---|
| None (new: `expression_parser` package, `__init__.py` re-exports) | `src/expression_parser/__init__.py` | none | CREATE_NEW | greenfield — src/ is empty, no existing component to extend |
| None (new: `api.calculate` facade) | `src/expression_parser/api.py` | none | CREATE_NEW | greenfield — src/ is empty, no existing component to extend |
| None (new: `ExpressionError` taxonomy — `ExpressionSyntaxError`, `DivisionByZeroError`, `DomainError`, `ExpressionOverflowError`) | `src/expression_parser/errors.py` | none | CREATE_NEW | greenfield — src/ is empty, no existing component to extend; declared imports: stdlib only |
| None (new: `Token`, `TokenType`) | `src/expression_parser/tokens.py` | none | CREATE_NEW | greenfield — src/ is empty, no existing component to extend; declared imports: stdlib only |
| None (new: `Lexer` — `tokenize`) | `src/expression_parser/lexer.py` | none | CREATE_NEW | greenfield — src/ is empty, no existing component to extend; declared imports: package-internal + stdlib |
| None (new: AST nodes `NumberLiteral`, `BinaryOp`, `UnaryNegation`, `FunctionCall`, `Expression` union) | `src/expression_parser/ast_nodes.py` | none | CREATE_NEW | greenfield — src/ is empty, no existing component to extend; declared imports: stdlib only |
| None (new: `Parser` — `parse` with depth/length guards) | `src/expression_parser/parser.py` | none | CREATE_NEW | greenfield — src/ is empty, no existing component to extend; declared imports: package-internal + stdlib |
| None (new: `Evaluator` — `evaluate`) | `src/expression_parser/evaluator.py` | none | CREATE_NEW | greenfield — src/ is empty, no existing component to extend; declared imports: package-internal + `math` |
| None (new: `FunctionSpec`, `FUNCTIONS` registry) | `src/expression_parser/functions.py` | none | CREATE_NEW | greenfield — src/ is empty, no existing component to extend; declared imports: `math`, `dataclasses`, `typing` |
| None (new: `Printer` — `to_source`) | `src/expression_parser/printer.py` | none | CREATE_NEW | greenfield — src/ is empty, no existing component to extend; declared imports: package-internal only |

## Wave: DISTILL / [REF] Scenario List

SSOT: per-slice `.feature` files under `tests/acceptance/expression-parser/` (atdd_pure per-slice JIT; future-slice scenarios ABSENT from disk, authored per-slice per this same contract). Current slice's scenarios active-RED at authoring (verified — see red-classification.md); shipped slices' scenarios GREEN. Contract shape of every scenario: pure-function (D11).

**Slice-01** (`walking-skeleton.feature`, shipped 57ad5dc — GREEN):

| Scenario | Tags | Real-Surface Binding |
|---|---|---|
| A whole-number formula returns its exact numeric value | `@slice-01 @walking_skeleton @driving_port @covers-R1 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| Spaces around a formula do not change its result | `@slice-01 @covers-R25 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| A formula can be checked first and evaluated afterwards | `@slice-01 @covers-R52 @contract-shape:pure-function` | `expression_parser.parse` + `expression_parser.evaluate` public API, in-process |
| An empty formula is rejected, pointing at the start | `@slice-01 @error @covers-R27 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| A formula made of an unrecognisable character is rejected at that character | `@slice-01 @error @covers-R28 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| Text after a complete formula is rejected at the leftover text | `@slice-01 @error @covers-R31 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |

Error-path ratio slice-01: 3/6 (50%, ≥40% mandate met). Error names bind per ADR-004 (`ExpressionSyntaxError.position`, 0-based).

**Slice-02** (`milestone-2-arithmetic.feature`, active-RED): file-level `@feature-expression-parser @acceptance` per the hardened tag contract — pytest-bdd projects feature-level tags onto all scenarios so the DES contract gate's `-m acceptance` collects them.

| Scenario | Tags | Real-Surface Binding |
|---|---|---|
| Multiplication is done before addition | `@slice-02 @covers-R37 @covers-R6 @covers-R8 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| A product of two numbers is exact | `@slice-02 @covers-R6 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| Division gives the exact fractional answer | `@slice-02 @covers-R7 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| A chain of divisions is worked left to right | `@slice-02 @covers-R7 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| A chain of subtractions is worked left to right | `@slice-02 @covers-R42 @covers-R9 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| Subtracting twice takes each amount off in turn | `@slice-02 @covers-R9 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| Dividing by zero is refused with a dedicated error | `@slice-02 @error @covers-R32 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| A division by zero anywhere in the formula is refused | `@slice-02 @error @covers-R32 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| A formula ending in an operator is rejected where the number is missing | `@slice-02 @error @covers-R29 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| An operator in place of a number is rejected at that operator | `@slice-02 @error @covers-R29 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |

Error-path ratio slice-02: 4/10 (40%, mandate met). Position pins (DISTILL-owned, consistent with slice-01 empty-input-at-0): a dangling operator reports the offset where the missing operand was expected (`"2 +"` → 3, end of input); an operator found where an operand was expected reports that operator's own offset (`"2 * / 3"` → 4). Scope note: R32's bracketed variant `1 / (2 - 2)` needs slice-03 grammar — deferred to slice-03; slice-02 covers R32 bracket-free (`1 / 0`, plus mid-formula propagation `1 / 0 + 5`).

**Slice-03** (`milestone-3-brackets-negation.feature`, active-RED 10/11 + 1 born-green regression pin): file-level `@feature-expression-parser @acceptance` per the hardened tag contract.

| Scenario | Tags | Real-Surface Binding |
|---|---|---|
| Brackets change the order of calculation | `@slice-03 @covers-R38 @covers-R14 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| Brackets nest inside brackets | `@slice-03 @covers-R15 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| A leading minus negates a number | `@slice-03 @covers-R10 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| A leading minus negates a whole bracketed group | `@slice-03 @covers-R10 @covers-R14 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| Negating twice restores the original value | `@slice-03 @covers-R12 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| A negated number can stand inside a product | `@slice-03 @covers-R10 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| A leading plus is not a valid way to write a number | `@slice-03 @error @covers-R13 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| Empty brackets are rejected where the content is missing | `@slice-03 @error @covers-R17 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| A bracket left open is rejected where the closing bracket is missing | `@slice-03 @error @covers-R16 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| A closing bracket that was never opened is rejected at that bracket | `@slice-03 @error @covers-R16 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| A division that only becomes zero inside brackets is still refused | `@slice-03 @error @covers-R32 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |

Error-path ratio slice-03: 5/11 (45%, mandate met). Position pins (same convention): `()` → 1 (the `)` found where content was expected, its own offset); `(1` → 2 (end of input, where `)` was expected); `(1 + 2) + 3)` → 11 (trailing `)`, its own offset); `+3` → 0. Unary-vs-power precedence (`-2 ^ 2`) intentionally NOT tested here — R11 is slice-04 scope. Born-green note: the `+3` scenario (R13) passed at authoring — the shipped slice-02 grammar already rejects a leading plus at position 0 as a structural byproduct ("expected a number"); kept as a permanent regression pin (not skipped, nothing to implement for it).

**Slice-04** (`milestone-4-powers.feature`, active-RED 10/10): file-level `@feature-expression-parser @acceptance` per the hardened tag contract.

| Scenario | Tags | Real-Surface Binding |
|---|---|---|
| A tower of powers is worked right to left | `@slice-04 @covers-R41 @covers-R5 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| The power is done before the multiplication | `@slice-04 @covers-R5 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| A leading minus applies after the power | `@slice-04 @covers-R39 @covers-R11 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| Bracketing the minus makes it part of the base | `@slice-04 @covers-R11 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| A negative exponent gives the reciprocal | `@slice-04 @covers-R40 @covers-R11 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| Zero to the power of zero is one | `@slice-04 @covers-R35 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| A result too large to represent is refused | `@slice-04 @error @covers-R34 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| An oversized result is refused even in the middle of a formula | `@slice-04 @error @covers-R34 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| Zero raised to a negative power is mathematically undefined | `@slice-04 @error @covers-R34 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| A power missing its exponent is rejected where the exponent should be | `@slice-04 @error @covers-R29 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |

Error-path ratio slice-04: 4/10 (40%, mandate met). **DESIGN Open Question 1 PINNED**: `0 ^ -1` → `DomainError` (math.pow raises ValueError → DomainError per the D15 translation table; mathematically an infinite result, but the D15 mapping is the contract — the "Zero raised to a negative power is mathematically undefined" scenario is the pin). Position pin: `2 ^` → 3 (end of input, where the exponent was expected — same convention as `2 +`). Steps housekeeping: `outcome` fixture + all step params typed `dict[str, object]`; `src/expression_parser/py.typed` marker added (package is D17 strict-typed) → `uv run mypy --strict tests/acceptance` fully clean.

**Slice-05** (`milestone-5-functions.feature`, active-RED 10/12 + 2 coincidental-green pins): file-level `@feature-expression-parser @acceptance` per the hardened tag contract.

| Scenario | Tags | Real-Surface Binding |
|---|---|---|
| The square root of nine is three | `@slice-05 @covers-R18 @covers-R24 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| A function name works in any letter case | `@slice-05 @covers-R22 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| Rounding up a negative number moves toward zero | `@slice-05 @covers-R20 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| Rounding down a negative number moves away from zero | `@slice-05 @covers-R21 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| Functions compose from the inside out | `@slice-05 @covers-R43 @covers-R19 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| Rounding up and rounding down decimals add to a whole number | `@slice-05 @covers-R44 @covers-R2 @covers-R20 @covers-R21 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| A negated function result takes part in a bigger formula | `@slice-05 @covers-R45 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| An unknown function name is rejected where the name starts | `@slice-05 @error @covers-R30 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| The square root of a negative number is mathematically undefined | `@slice-05 @error @covers-R33 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| A function name broken by a space is not recognised | `@slice-05 @error @covers-R26 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| A function without its brackets is rejected where the bracket should be | `@slice-05 @error @covers-R24 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |
| A function with nothing between its brackets is rejected | `@slice-05 @error @covers-R24 @contract-shape:pure-function` | `expression_parser.calculate` public API, in-process |

Error-path ratio slice-05: 5/12 (42%, mandate met). Position pins (same convention): `FOO(1)` → 0 (unknown name, name-start offset); `SQ RT(4)` → 0 (`SQ` unknown at its start); `SQRT 4` → 5 (the `4` found where `(` was expected, its own offset); `SQRT()` → 5 (the `)` found where the argument was expected). Scope notes: (a) **R2 pulled into slice-05** — minimal `digits.digits` decimal lexing needed by the `CEIL(1.2) + FLOOR(1.8)` worked example; R3 leading-dot stays slice-06. (b) **R26 split** — function-name-whitespace half covered here (`SQ RT(4)`); number-whitespace half (`1 . 5`) stays slice-06. (c) **R23 (one-line extensibility) deliberately NOT AT-covered** — witnessed by the DELIVER feature-end KPI-5 demonstration (add `ROUND`, diff shows `functions.py` only); the row stays visibly AT-uncovered in the checklist by design; registry closedness is observably pinned by the `FOO(1)` scenario (R30). (d) **Coincidental-green (2/12)**: `FOO(1)` and `SQ RT(4)` passed at authoring — the current lexer's unrecognised-letter rejection happens to emit the same class+position as the final unknown-name rejection (name-start offset). Not skipped; kept as observable-contract pins — DELIVER must keep them green while replacing the mechanism (letters become identifiers; unknown names rejected by the FUNCTIONS registry lookup).

**Slice-06 — FINAL** (`milestone-6-hardening.feature` 11 scenarios + `tests/property/test_spec_properties.py` 4 hypothesis tests + `tests/nfr/test_limits_and_performance.py` 4 probes; active-RED 7/19 + 12 born-green pins): file-level `@feature-expression-parser @acceptance`; pytest files marked `unit` so the contract gate collects them.

| Scenario / test | Tags / marker | Real-Surface Binding |
|---|---|---|
| A fraction can be written with a leading dot | `@slice-06 @covers-R3 @contract-shape:pure-function` | `expression_parser.calculate`, in-process |
| A formula with no spaces at all gives the textbook answer | `@slice-06 @covers-R25 @contract-shape:pure-function` | `expression_parser.calculate`, in-process |
| Extra spaces everywhere do not change the answer | `@slice-06 @covers-R25 @contract-shape:pure-function` | `expression_parser.calculate`, in-process |
| A space inside a number is rejected at the stray dot | `@slice-06 @error @covers-R26 @contract-shape:pure-function` | `expression_parser.calculate`, in-process |
| A number ending in a bare dot is rejected at that dot | `@slice-06 @error @covers-R4 @contract-shape:pure-function` | `expression_parser.calculate`, in-process |
| Scientific notation is not part of the language | `@slice-06 @error @covers-R4 @contract-shape:pure-function` | `expression_parser.calculate`, in-process |
| One hundred levels of brackets are handled | `@slice-06 @covers-R47 @contract-shape:pure-function` | `expression_parser.calculate`, in-process |
| Brackets nested beyond the limit are refused, never a crash | `@slice-06 @error @covers-R47 @contract-shape:pure-function` | `expression_parser.calculate`, in-process |
| A formula just under ten thousand characters is handled | `@slice-06 @covers-R46 @contract-shape:pure-function` | `expression_parser.calculate`, in-process |
| A formula longer than ten thousand characters is refused | `@slice-06 @error @covers-R46 @contract-shape:pure-function` | `expression_parser.calculate`, in-process |
| An absurdly long chain of minus signs is refused, never a crash (Phase C reloop c1) | `@slice-06 @error @covers-R47 @contract-shape:pure-function` | `expression_parser.calculate`, in-process |
| A power tower stacked beyond reason is refused, never a crash (Phase C reloop c1) | `@slice-06 @error @covers-R47 @contract-shape:pure-function` | `expression_parser.calculate`, in-process |
| The same formula always gives the same answer | `@slice-06 @covers-R49 @contract-shape:pure-function` | `expression_parser.calculate`, in-process |
| `test_round_trip_via_to_source` (hypothesis) | `unit` / `# covers: R50` `@property`-class | `expression_parser.to_source` + `parse`, in-process |
| `test_calculate_is_total_finite_or_typed_error` (hypothesis) | `unit` / `# covers: R36` `@property`-class | `expression_parser.calculate`, in-process |
| `test_abs_is_never_negative` (hypothesis) | `unit` / `# covers: R51` `@property`-class | `expression_parser.calculate`, in-process |
| `test_floor_le_value_le_ceil` (hypothesis) | `unit` / `# covers: R51` `@property`-class | `expression_parser.calculate`, in-process |
| `test_1000_char_formula_well_under_10ms` | `unit` / `# covers: R48` | `expression_parser.calculate`, in-process |
| `test_nesting_at_limit_100_is_handled` | `unit` / `# covers: R47` | `expression_parser.calculate`, in-process |
| `test_nesting_beyond_limit_never_stack_overflows` | `unit` / `# covers: R47` | `expression_parser.calculate`, in-process |
| `test_input_at_10000_char_limit_is_handled` | `unit` / `# covers: R46` | `expression_parser.calculate`, in-process |

Error-path ratio slice-06 Gherkin: 5/11 (45%, mandate met). **DESIGN Open Question 3 PINNED** (`to_source` canonical form, in the property-file docstring): numbers `str(value)`; functions `NAME(inner)` UPPERCASE; unary negation `(-inner)`; binary `(left op right)` fully bracketed with one space around the operator — unambiguous by construction, so `parse(to_source(e)) == e` exactly (covers the `((-x) ^ y)` base-of-power trap). **Open Question 2 resolved as planned**: depth guard covered for parse-produced ASTs only. Position pins: `1 . 5` → 2; `1.` → 1; `2e10` → 1 (the `e10` unknown-name start). RED findings: the shipped recursive evaluator RecursionErrors on a left-deep 2500-term sum — the R46 "within limit handled" legs are genuinely RED (crafter needs iterative evaluation or equivalent headroom, D14/ADR-002). Born-green (12/19, honest pins): whitespace variants, malformed-literal positions (coinciding class+position), 100-deep nesting, determinism, perf budget, finite-or-typed + ABS + FLOOR/CEIL properties (guards shipped in slices 02/04/05). `ast_nodes` imported in the property file as generator input only (public `Expression` union, D10) — assertions bind to public `parse`/`evaluate`/`to_source`/`calculate`. **Phase C reloop cycle 1 (AT_GAP_IN_DELIVERY_SCOPE)**: crafter's A_GREEN flagged two un-guarded grammar recursions not pinned by any AT — 2 `@error @covers-R47` scenarios added (deep unary chain `"-"*5000+"7"` at 5 001 chars; power tower `"2^"*3000+"2"` at 6 001 chars — both within the 10k length limit so they isolate RECURSION depth, not length). Verified: 2 failed (captured `RecursionError` → assertion), 68 passed, zero regressions. Slice-06 Gherkin now 13 scenarios (7 error, 54%).

## Wave: DISTILL / [REF] WS Strategy

Strategy: **in-process driving port** (Architecture-of-Reference Driving default). Pure stateless library with zero external adapters — the real entry point IS the import surface, so the GOOS "first AT = walking skeleton" runs the real `calculate` in-process; subprocess-e2e is exempt (policy case 1: pure library, no CLI/HTTP/hook entry). The `@walking_skeleton` scenario proves lexer → parser → evaluator + typed-error channel + API shape end-to-end on `calculate("42")`.

## Wave: DISTILL / [REF] Adapter Coverage

**None — zero driven adapters** (D9: no filesystem, network, clock, randomness, subprocess, vendor SDK). No `@real-io` obligation exists; the table is explicitly empty, not omitted. Sole environmental dependency (CPython call stack) is owned by D14 guards, probed by slice-06 NFR ATs.

## Wave: DISTILL / [REF] Scaffolds

| File | Marker | Content |
|---|---|---|
| `src/expression_parser/__init__.py` | `__SCAFFOLD__ = True` | API stubs `parse`/`evaluate`/`calculate`/`to_source` raising `NotImplementedError("__SCAFFOLD__ slice-01")`; `Expression` placeholder; `__all__` re-exports |
| `src/expression_parser/errors.py` | none — **contract, not scaffold** | full typed taxonomy (D12/ADR-004): `ExpressionError`, `ExpressionSyntaxError(.position)`, `DivisionByZeroError`, `DomainError`, `ExpressionOverflowError` |
| `pyproject.toml` | — | package `expression-parser`, src layout, Python ≥3.12, zero runtime deps, dev group pytest/pytest-bdd/hypothesis, pytest config (`testpaths`, `*_steps.py` collection) |

RED verified: `uv run pytest tests/acceptance -q` → **6 failed** (all `NotImplementedError: __SCAFFOLD__ slice-01`), 0 collection errors, 0 skipped. Classification: `docs/feature/expression-parser/distill/red-classification.md` — all MISSING_FUNCTIONALITY.

## Wave: DISTILL / [REF] Test Placement

`tests/acceptance/expression-parser/` (feature files + `steps/`). Rationale: matches DEVOPS CI stage 5 (`uv run pytest tests/acceptance`) and leaves `tests/unit`, `tests/property`, `tests/nfr` (stages 4, 6) free for DELIVER-authored inner-loop tests. Step modules named `*_steps.py`, registered as pytest collection targets in `pyproject.toml`.

## Wave: DISTILL / [REF] Driving Adapter Coverage

Driving surface = public API only (no CLI/HTTP/hook in DESIGN — nothing to cover by subprocess). All four driving ports from DESIGN are exercised by slice-01 or planned: `calculate` (4 scenarios), `parse`+`evaluate` (1 scenario), `to_source` (slice-06 round-trip PBT, per slice→rows mapping). Future-slice plan: each DELIVER slice authors its own `.feature` under `tests/acceptance/expression-parser/` with file-level `@feature-expression-parser` + per-scenario `@slice-NN` + `@covers-Rn` tags, binding to the same in-process public API — per this contract.

## Wave: DISTILL / [REF] Pre-requisites

| # | Dependency | Status |
|---|---|---|
| 1 | DESIGN driving ports (`calculate`/`parse`/`evaluate`/`to_source`, error taxonomy per ADR-004) | bound — signatures scaffolded, taxonomy fully defined |
| 2 | DEVOPS environment matrix (`environments.yaml`): uv, `uv run pytest`, byte-identical local/CI | applied — verified locally with uv |
| 3 | ATDD infrastructure policy | bootstrapped at `docs/architecture/atdd-infrastructure-policy.md` (first DISTILL in project) |
| 4 | Git repo / CI workflows | deferred to DELIVER (D-DEVOPS spec binds it) |

## Wave: DISTILL / [REF] Requirement Checklist

Pointer: `docs/feature/expression-parser/distill/requirement-checklist.md` — **52 rows** (R1–R52), categories functional/validation/e2e/nfr/build (no ui/security rows — none exist in SPEC). Coverage markers: Gherkin `@covers-Rn` + `# covers: Rn` in step bodies.

Status: **slice-01 covers R1, R25 (partial — surrounding whitespace only; full variants slice-06), R27, R28, R31, R52.** Remaining rows assigned to slices 02–06 for DELIVER per-slice JIT authoring:

| Slice | Requirement rows | Worked examples (§4.3) |
|---|---|---|
| slice-01 | R1, R25(partial), R27, R28, R31, R52 | — |
| slice-02 | R6, R7, R8, R9, R29, R32, R37, R42 | `1+2*3`=7, `10-2-3`=5 |
| slice-03 | R10, R12, R13, R14, R15, R16, R17, R38, R32(bracketed variant `1 / (2 - 2)`) | `(1+2)*3`=9 |
| slice-04 | R5, R11, R34, R35, R39, R40, R41 | `-2^2`=-4, `2^-3`=0.125, `2^3^2`=512 |
| slice-05 | R2 (pulled in — plain decimals), R18, R19, R20, R21, R22, R23 (feature-end KPI-5 demo, not an AT), R24, R26 (function-name half), R30, R33, R43, R44, R45 | `SQRT(ABS(-16))`=4, `CEIL(1.2)+FLOOR(1.8)`=3, `-(3+SQRT(4))*2`=-10 |
| slice-06 | R3, R4, R25(full), R26 (number half), R36, R46, R47, R48, R49, R50, R51 | — |

All 52 rows mapped (0 orphans); all nine §4.3 worked examples appear (R37–R45, slices 02–05). DESIGN open questions 1–3 (owner DISTILL) pinned to slices: Q1 `0^-1` expected class → slice-04 AT; Q2 depth-guard on hand-built ASTs → slice-06 (cover parse-produced only unless DELIVER opts in); Q3 `to_source` canonical form → pinned when authoring the slice-06 round-trip PBT.

## Wave: DELIVER / [REF] Implementation Summary

Pure, stateless Python ≥3.12 library `expression_parser` shipped through 6 carpaccio slices (atdd_pure): lexer → recursive-descent parser (depth/length-guarded) → iterative post-order evaluator, plus `to_source` printer (round-trip) and the one-line-extensible function registry (SQRT/ABS/CEIL/FLOOR + ROUND via the KPI-5 demo). Public API `parse`/`evaluate`/`calculate`/`to_source`; typed error family per ADR-004. Zero runtime dependencies.

## Wave: DELIVER / [REF] Files Modified

| Category | Files |
|---|---|
| Production | `src/expression_parser/{__init__,api,errors,tokens,lexer,ast_nodes,parser,evaluator,functions,printer}.py` + `py.typed` (10 modules, all CREATE per Reuse Analysis) |
| Tests | 6 `.feature` files (60 scenarios) + `steps/` (pytest-bdd), `tests/property/test_spec_properties.py` (4 hypothesis), `tests/nfr/test_limits_and_performance.py` (4), `tests/unit/` (11 pins incl. ROUND demo + mutation-gap pins) |
| Infra/docs | `pyproject.toml`, `.github/workflows/ci.yml`, `CLAUDE.md`, `docs/product/*` SSOT updates, `docs/evolution/expression-parser-evolution.md` |

## Wave: DELIVER / [REF] Scenarios Green Count

**60 of 60** Gherkin scenarios + 24 pytest tests = **84 of 84** green (2026-07-05, HEAD of feature-end cycle). Slice ledger: 6/6 rows `shipped`, each with `SliceCommitVerified` (commits 57ad5dc, f5fecb8, d6f7e7c, c1d789a, 2b164d4, 3d1504d).

## Wave: DELIVER / [REF] DoD Check

| DoD item | Verdict |
|---|---|
| All 6 slices shipped behind green per-slice ATs | PASS |
| KPI 1: 9/9 §4.3 worked examples exact | PASS |
| KPI 2: 100% §4.2 error classes + 0-based positions | PASS |
| KPI 3: property invariants hold (0 hypothesis counterexamples) | PASS |
| KPI 4: <10ms/1k chars (~0.5ms measured); 10k chars/100 depth, no stack overflow | PASS |
| KPI 5: one-line extensibility demonstrated (ROUND = 1 dict entry, 0 pipeline edits) | PASS |
| Whitespace variants identical; any-case function names | PASS |
| API pure and stateless (no I/O; D9 zero driven ports) | PASS |
| All 6 charters examined with PASS verdicts | PASS |

## Wave: DELIVER / [REF] Demo Evidence

KPI-5 demo: `git diff --stat` at registry edit = `functions.py | 1 +` only; `tests/unit/test_round_extensibility.py` green (`ROUND(2.5)`=2.0 banker's, `round(2.4)`=2.0, `ROUND(3.5)`=4.0). Vera examine probes (per charter session logs): `calculate("42")`→42.0 · `1 + 2 * 3`→7.0 · `2 ^ 3 ^ 2`→512.0 · `SQRT(ABS(-16))`→4.0 · 150-deep nesting→typed "expression too complex" · `1/0`→DivisionByZeroError, never Infinity.

## Wave: DELIVER / [REF] Quality Gates

| Gate | Outcome |
|---|---|
| Per-slice refactor (L1-L6, crafter-B separate instance) | 6/6 run (3 near-no-op, 3 no-op — code clean at authoring) |
| Feature-end batch refactor | LEAN (stale docstring refs; import-linter contract hardened) |
| Adversarial review | 6/6 slice reviews + deep feature-end review: APPROVED, 0 blockers total |
| EXAMINE (Vera, real-surface) | 7 verdicts recorded, all PASS (incl. slice-01 re-examine after charter/ADR-004 reconciliation) |
| Mutation (mutmut 3.6.0) | 548 mutants: 496 caught, 52 survived → **90.5% kill**; 0 real-logic survivors on parser/evaluator; survivors = error-message prose (unpinned by contract) + assert_never proofs + 1 equivalent |
| Static | mypy --strict clean · ruff clean · import-linter D17 KEPT · coverage 97% line+branch |
| Integrity | `des verify-slice-commit` 6/6 `SliceCommitVerified`; trailer audit clean |

## Wave: DELIVER / [REF] Pre-requisites

DISTILL scenarios (60, per-slice JIT) + DESIGN component manifest (10 components, all shipped) + DEVOPS environment matrix (uv, byte-identical local/CI commands). Feature-end EXAMINE hostile re-walk: the hostile-input charter was walked on the COMPLETE feature at slice-06 with adversarial probes (14 hostile inputs, limits, timing) — recorded PASS; remaining charters each carry a PASS on the finished-through-their-slice surface. Deep review + batch-refactor + gate records sealed via `des feature-end run`.

## Wave: DELIVER / [WHY] Upstream Issues

1. Charter↔ADR-004 drift (DISCUSS charters used SPEC error labels; DESIGN pinned `ExpressionError` family) — back-propagated: all 6 charters rebound, slice-01 re-examined PASS.
2. nWave install defects found and repaired locally (documented in `.nwave/install-repairs.md`): missing `des.adapters.driven.output` package broke `run-contract-gate`/`commit-slice` (shimmed); `des` interpreter ladder cannot find the project venv without PATH prefix. Report upstream to nwave-ai.
3. `atdd_pure.carpaccio_slice_max` raised 3→13 in `.nwave/config.yaml` (spec-conformance feature: AT counts per slice are inherently 6-13; re-slicing the DISCUSS-validated 6-slice plan into ~17 micro-slices would destroy independent value). Recorded as a deliberate config decision.
