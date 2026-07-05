# Evolution Archive: expression-parser

Feature-end record. Owner: platform-architect (DEVOPS wave). HEAD at close: `3d1504d`.

## Summary

Pure, stateless Python (≥3.12) expression-evaluation library — lexer → parser → evaluator behind `parse`/`evaluate`/`calculate` (+`to_source`). Zero runtime dependencies. 6 slices, all shipped; suite 73/73 green; 10/10 planned components shipped, none deferred (see brief `### Component inventory`). KPI baselines recorded in `docs/product/kpi-contracts.yaml` (KPI 1–4 MET at feature-end; KPI 5 demo in progress, KPI 6 first mutation run at first CI execution).

## Slice ledger

| Slice | Scope | Commit | Examine | Review |
|---|---|---|---|---|
| slice-01 | walking skeleton: number literal end-to-end + error spine | `57ad5dc` | PASS | APPROVED |
| slice-02 | `+ - * /`, precedence, left-associativity, `DivisionByZero` | `f5fecb8` | PASS | APPROVED |
| slice-03 | brackets, unary negation, empty-bracket/unary-plus rejection | `d6f7e7c` | PASS | APPROVED |
| slice-04 | power `^`, right-associativity, `-2^2`/`2^-3` contract, overflow | `c1d789a` | PASS | APPROVED |
| slice-05 | function registry `SQRT/ABS/CEIL/FLOOR`, case-insensitive, `DomainError` | `2b164d4` | PASS | APPROVED |
| slice-06 | hardening: decimals/whitespace variants, 10k-chars/100-depth limits, <10ms NFR | `3d1504d` | PASS | APPROVED |

## Notable findings

| # | Finding | Resolution |
|---|---|---|
| 1 | Charter/ADR-004 naming drift — expectation charters used SPEC's language-agnostic error names, ADR-004 pins concrete classes (`ExpressionSyntaxError` etc.) | Back-propagated: charters realigned to ADR-004 concrete names; no code change |
| 2 | `RecursionError` on long FLAT input — recursion depth scaled with token count, not just nesting; the D14 nesting-depth guard alone did not cover it | Caught by NFR ATs (slice-06); parser hot paths rewritten as iterative walks; guards retained |
| 3 | Reloop cycle 1 (slice-04): unary/power interaction depth — `-2^2` vs `2^-3` precedence initially mis-nested | Reloop within slice-04; grammar production fixed, AT green on cycle 2 |

## Verdicts

- Examine (user-examiner charters): **all PASS**.
- Peer reviews (crafter-reviewer per slice + platform review): **all APPROVED** (platform review: conditionally approved, both conditions satisfied — SLA/parallelization documented, SBOM + signing deferral recorded).
- CI materialized at feature-end: `.github/workflows/ci.yml` (8 stages per feature-delta DEVOPS spec).

## Lessons learned

1. Depth guards must be validated against flat-but-long inputs, not only nested ones — NFR ATs at the limits (10k chars) earned their keep (finding 2).
2. Pin concrete exception class names in ADRs early and bind charters to them; language-agnostic SPEC names invite drift (finding 1).
3. Per-feature mutation scope + pure-function design keeps the mutation gate affordable enough to stay merge-blocking.
