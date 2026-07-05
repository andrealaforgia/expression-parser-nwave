# RED Classification: expression-parser (slice-01)

Run: `uv run pytest tests/acceptance -q` — 6 failed, 0 errors, 0 skipped (Python 3.14, pytest-bdd).
Verdict: **all RED-for-right-reason (MISSING_FUNCTIONALITY). Zero BROKEN. Zero SKIPPED. Handoff to DELIVER unblocked.**

| Scenario | Failure | Classification |
|---|---|---|
| A whole-number formula returns its exact numeric value | `NotImplementedError: __SCAFFOLD__ slice-01` from `calculate` | MISSING_FUNCTIONALITY ✅ |
| Spaces around a formula do not change its result | same | MISSING_FUNCTIONALITY ✅ |
| A formula can be checked first and evaluated afterwards | same, from `parse` | MISSING_FUNCTIONALITY ✅ |
| An empty formula is rejected, pointing at the start | same | MISSING_FUNCTIONALITY ✅ |
| A formula made of an unrecognisable character is rejected at that character | same | MISSING_FUNCTIONALITY ✅ |
| Text after a complete formula is rejected at the leftover text | same | MISSING_FUNCTIONALITY ✅ |

Scaffold: `src/expression_parser/__init__.py` (`__SCAFFOLD__ = True`, API stubs) +
`src/expression_parser/errors.py` (taxonomy FULLY defined — contract, not scaffold).
GREEN = replace stub bodies with the real pipeline; error scenarios go green only
when `ExpressionSyntaxError` is raised with the correct 0-based position.
