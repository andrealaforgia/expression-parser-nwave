# ADR-001: Python ≥3.12, zero runtime dependencies, uv/pytest/hypothesis dev stack

## Status
Accepted (2026-07-05)

## Context
Pure, stateless expression-evaluation library (SPEC §5.2). SPEC §7.3 mandates property-based tests; §4.1 mandates IEEE-754 doubles; §6 mandates determinism and <10ms/1k chars. DISCUSS locked `atdd_pure` mode — Gherkin ATs authored in DISTILL. Fast iteration valued over raw speed; no deployment target beyond "importable package".

## Decision
- **Runtime**: Python ≥3.12 (native IEEE-754 floats, structural pattern matching, `dataclass(frozen=True, slots=True)`, modern union syntax). **Zero runtime dependencies** — stdlib only (`math`, `dataclasses`, `enum`, `typing`).
- **Dev/test stack** (pinned minimums, all OSS): uv ≥0.7 (MIT/Apache-2.0, env+packaging), pytest ≥8.3 (MIT), pytest-bdd ≥8.1 (MIT, Gherkin ATs for DISTILL), hypothesis ≥6.130 (MPL-2.0, property-based tests per SPEC §7.3), ruff ≥0.11 (MIT, lint+format), mypy ≥1.15 --strict (MIT), import-linter ≥2.3 (BSD-2, layering enforcement).
- **Layout**: `src/` layout, package `src/expression_parser/`, `pyproject.toml` with uv.

## Alternatives Considered
- **TypeScript/Node**: viable (fast-check for PBT) but weaker Gherkin/BDD tooling fit with the nWave pipeline; no advantage for a pure library; team direction pinned Python.
- **Rust**: best raw performance, irrelevant here — O(n) Python is orders of magnitude under the 10ms budget; slower iteration for 6 one-day slices.
- **Python with a parser generator dependency (Lark, pyparsing)**: violates zero-dependency goal; grammar is 7 productions — a generator adds more surface than it removes (see ADR-002).

## Consequences
- Positive: hypothesis is best-in-class PBT; zero runtime deps = zero supply-chain risk for consumers; IEEE-754 native; uv gives reproducible dev envs.
- Negative: CPython recursion limit interacts with 100-level nesting NFR — mitigated by explicit depth guard (ADR-002). Sub-10ms budget must be verified empirically (slice-06), not assumed.
