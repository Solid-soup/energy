# Repository agent guidance

Follow SS-MDREC-001 in Solid-soup/layer-energy-platform (proposed PR #1678) and local governance. Resolve current HEAD, open PRs and exact-head CI before changes.

## Repository rules
This repository owns advisory-governance specification, not grid physics. Normative contract/CONTRACT.md, schema/ and fixtures/ define Decision, Outcome and Lesson parity. Implementations remain separate in Markets and Energy Platform; no cross-imports or shared runtime. Run python conformance/check.py --results path/to/results.json against actual producer results. Changes require explicit contract versioning, parity verification and consumer compatibility review. Do not duplicate producer engines or grant advice physical authority.

## Execution and handoff
Recover existing work before rebuilding. Inspect actual manifests and CI, reproduce failures, fix root causes, add relevant regression tests and commit scoped changes. Prefer existing PRs. Verify exact-head CI and independent review before integration. No secrets, destructive operations or unauthorized publication. Record actual tests, SHA, PR, evidence, blockers and next executable action. Continue independent approved work if blocked.
