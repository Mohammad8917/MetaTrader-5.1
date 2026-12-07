# Stage 0 — Five-finding remediation plan

**Repository:** Mohammad8917/MetaTrader-5.1  
**Target:** PR #3 branch `engineering/stage0-review-candidate-20261207`  
**Policy:** no production Batch 01, no main merge, no cleanup and no claim of Stage 0 closure from this plan.

## Execution register

| ID | Finding | Required implementation / evidence | Exit condition |
|---|---|---|---|
| GOV-FIX-001 | Exact SHA / CI evidence chain | Record the latest successful run only with its exact `head_sha`; preserve historical runs as history; distinguish the last verified SHA from the current unverified candidate; update PR narrative only after new CI completes. Never claim the commit containing an embedded run ID is verified by a run that did not test that commit. | GitHub PR head SHA, successful run head SHA and all required jobs match exactly; status register clearly states its last verified SHA. |
| GOV-FIX-002 | Non-transferable debt enforcement | Structured finding lifecycle with stable ID, owner, scope, severity, resolving commit, tests and independent verification; evaluator blocks open debt, failed/missing checks, missing review and owner acceptance. | Adversarial tests prove every rejection path; formal closure command returns ELIGIBLE only with complete evidence; independent owner/reviewer evidence exists. |
| ARCH-FIX-001 | Drawing Port canonical ownership | Compare consumer-owned port, neutral shared contract and versioned message boundary. No option is preselected. Record the owner's decision, dependency direction, DI, lifecycle, errors, identity, idempotency and user-object preservation. | Approved ADR and consistent architecture/dependency rules/static allowlist/contract and integration tests. |
| BUILD-FIX-001 | Reproducible dependency resolution | Generate a complete Python 3.13.17 lock including transitive dependencies and hashes in a clean supported environment; pin the installer/lock generator; use the lock in Ubuntu and Windows CI; verify clean installs and pyproject/lock consistency. | Repeated clean installs resolve identical artifacts on supported OSes; CI consumes the lock; no unpinned transitive dependency remains. |
| GOV-FIX-003 | GitHub merge enforcement / independent review | Owner/Admin configures main ruleset requiring PR, independent approval, stale-review dismissal, resolved conversations, exact required checks, up-to-date branch, no force push/delete and no bypass; a reviewer other than author reviews full diff. | Live ruleset settings and negative enforcement test are evidenced; independent approval is recorded on the final exact diff. |

## Order and non-transferable hand-offs

1. Correct the stale evidence record and establish the evidence protocol (GOV-FIX-001).
2. Add and test the finding lifecycle evaluator (GOV-FIX-002).
3. Obtain the drawing-port ownership decision before affected drawing batches (ARCH-FIX-001).
4. Generate and verify the full lock in real clean environments (BUILD-FIX-001).
5. Obtain Owner/Admin ruleset enforcement and independent review (GOV-FIX-003).
6. Run a fresh full review and exact-head CI after all changes. Any new commit invalidates the prior exact-head CI claim.

Preparation may be parallelized only where no decision or output is consumed prematurely. An unresolved in-scope finding cannot be relabeled as external backlog or moved to the next Batch.

## Current evidence limits

- CI run 47825412325 passed on SHA `181265e2d1d6ccc808f690948930e31236271177`: all three jobs passed; pytest reported 34 passed. This proves only that exact SHA.
- The current PR head will change when this plan is committed; it is UNVERIFIED until a new CI run succeeds on that new SHA.
- The repository connection can read rulesets/protection, but the available GitHub write actions do not expose ruleset administration. Owner/Admin action is required.
- No independent review is recorded yet.
- A full transitive lock is not to be fabricated from guessed package versions; it must be generated and tested in a clean resolver environment.
- No live MT5 terminal/chart evidence is implied by wheel installation or import success.

## Preservation constraints

No production file is added or removed by this remediation plan. No legacy branch, PR, artifact or test is deleted. Existing planned features and module boundaries remain intact.