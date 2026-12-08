# Stage 0 — Five-finding remediation plan

**Repository:** Mohammad8917/MetaTrader-5.1  
**Target:** PR #3 branch `engineering/stage0-review-candidate-20261207`  
**Policy:** no production Batch 01, no main merge, no cleanup and no claim of Stage 0 closure from this plan.

## Execution register

| ID | Finding | Required implementation / evidence | Exit condition |
|---|---|---|---|
| GOV-FIX-001 | Exact SHA / CI evidence chain | Record the latest successful run only with its exact `head_sha`; preserve historical runs as history; distinguish the last verified SHA from the current unverified candidate; update PR narrative only after new CI completes. Never claim the commit containing an embedded run ID is verified by a run that did not test that commit. | GitHub PR head SHA, successful run head SHA and all required jobs match exactly; status register clearly states its last verified SHA. |
| GOV-FIX-002 | Non-transferable debt enforcement | Structured finding lifecycle with stable ID, owner, scope, severity, resolving commit, tests and independent verification; evaluator blocks open debt, failed/missing checks, missing review and owner acceptance. | Adversarial tests prove every rejection path; formal closure command returns ELIGIBLE only with complete evidence; independent owner/reviewer evidence exists. |
| ARCH-FIX-001 | Drawing Port canonical ownership | Option B approved by the owner. Implement neutral `contracts.drawing_port` DTOs/Protocol, static import rules, lifecycle/error semantics, stable identity, idempotency, revisions and user-object preservation. Wire concrete chart and MT5 adapter only in their planned production batches. | Contract/static tests pass on exact SHA; later adapter/DI/integration tests and real Windows MT5 user-object-preservation evidence pass before affected Batch acceptance. |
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

## ARCH-FIX-001 — Option B execution record

**Owner decision:** Option B (neutral shared contract package) approved on 2026-12-07.  
**Canonical path:** `contracts/drawing_port.py`.  
**Permitted dependency graph:** `chart -> contracts.drawing_port`; `mt5.graphical_objects -> contracts.drawing_port`; composition root injects the adapter.

The contract module is a Stage 0 supporting architecture artifact and is deliberately excluded from the 189 production paths / 19 Batch allocation. It contains no adapter, terminal calls, drawing planner, fallback, or fake runtime. The current repository has no `chart` or `mt5.graphical_objects` implementation package, so their wiring is a future planned-batch obligation, not a completed claim.

The contract defines chart/symbol/timeframe scope; namespace + stable object key; typed time/price or pixel coordinates; create/update/delete/readback; immutable request/result DTOs; typed status/error; required mutation idempotency keys; optimistic revision checks; source evidence/lifecycle/change reason; and fail-closed `UNAVAILABLE`. Adapters must prove scoped ownership and never mutate user-created or foreign objects.

**Current state:** decision approved; neutral contract/static tests passed on exact candidate SHA `9428571cef0d8c852661c461c50581c0b7f2afbc` in CI run `47859642580` (48 tests; all three jobs successful). Concrete adapters, composition-root injection, native object semantics and real Windows terminal evidence remain OPEN. ARCH-FIX-001 therefore remains IN_PROGRESS.

## GOV-FIX-001 — exact-SHA evidence clarification

This clarification makes the existing GOV-FIX-001 evidence rule explicit; it does not invalidate, downgrade, or retrospectively reinterpret CI evidence that was valid for the exact commit it tested. In particular, the successful exact-head CI evidence for `adc8b0b57fb581e15ff39c3ebc3a8d487085b0b4` in runs `47860453061` and `47860469993` remains valid evidence for that SHA.

The status register must record the latest independently verified checkpoint available at the time of its commit and must not self-certify the commit containing that record. The current PR head must be verified independently against the live GitHub Actions run `head_sha`, with every required job successful on that exact SHA. The PR narrative must reflect the current verified head only after the run completes.

The recorded checkpoint SHA and the live verified candidate SHA may differ by design. This difference is acceptable only when the exact relationship is externally verifiable and explicitly documented. A later commit does not inherit an earlier commit's CI result: each subsequent candidate head remains UNVERIFIED until its own exact-head run completes successfully.

This clarification concerns GOV-FIX-001 only. Ruleset configuration, main-branch protection, independent review, and final Stage 0 acceptance remain governed by GOV-FIX-003 and the Stage 0 acceptance gates; they are not additional exit conditions for GOV-FIX-001.

**Status: RESOLVED (2026-12-07; GOV-FIX-001 exact-SHA evidence scope only).**

- Verified PR #3 HEAD: `72f228e5b090c4d2b80d77452512aab54ce73916`.
- Exact-head GitHub Actions run: [47880488758](https://github.com/Mohammad8917/MetaTrader-5.1/actions/runs/47880488758); its `head_sha` equals the PR HEAD exactly.
- All three required jobs succeeded: `Python 3.13.17 quality (Ubuntu)`, `MetaTrader5 CPython 3.13 Windows wheel`, `Secret scanning`.
- The prior status-register checkpoint was `68563e71dfed7f6797c9b2f37038e71926ecbde1`; GitHub commit metadata confirms it is the direct parent of the verified candidate `72f228e5b090c4d2b80d77452512aab54ce73916`. This checkpoint/candidate relationship is externally verifiable and is documented in the PR #3 narrative.
- The resolution commit records `72f228e5b090c4d2b80d77452512aab54ce73916` as `last_verified_commit`, its verified parent. The resolution commit itself is **not** certified by this record and remains pending its own exact-head CI; no pending-candidate field was added.

This resolution closes GOV-FIX-001 only. It does not close or alter GOV-FIX-002, ARCH-FIX-001, BUILD-FIX-001, or GOV-FIX-003, and it does not authorize Batch 01 or PR merge.


## GOV-FIX-002 — canonical lifecycle and non-transferable debt enforcement

**Lifecycle vocabulary (closed set):** `OPEN`, `IN_PROGRESS`, `BLOCKED`, `CLOSED`. Values such as `RESOLVED`, `OWNER_AND_REVIEWER_ACTION_REQUIRED`, or descriptive status suffixes are not lifecycle states. Descriptive progress belongs in the finding note, not in the status field.

**Canonical source and consistency:** `docs/IMPLEMENTATION_STATUS.json` contains the full `active_findings` records and the compact `remediation_plan.findings` summaries. Both registries must be non-empty, have exactly the same unique finding IDs, and use identical lifecycle statuses. The full registry validates required identity/ownership/scope fields. The plan registry validates ID, status and explanatory note; it is not allowed to silently omit or relabel an active finding.

**Closure evidence:** a `CLOSED` active finding requires a full 40-character resolving commit SHA; one or more executed test records with a non-empty exact command, a `subject_sha` equal to the resolving commit, an HTTPS evidence URL, PASS result, positive collected count, and zero skipped, xfailed, xpassed and flaky tests. It also requires a distinct verifier identity, an explicit `required_verification` class (`AUTOMATED_CI` or `HUMAN_REVIEW`), a matching verification type, an HTTPS evidence URL appropriate to that class, and PASS on the same commit. A non-CLOSED finding must not carry active `resolution` evidence. Historical evidence fields may be retained, but do not replace the canonical closure record. Automated CI evidence does not substitute for the independent human PR approval required by GOV-FIX-003.

**Mandatory phase checks:** the evaluator owns a fixed set of required checks: `quality`, `windows_mt5_wheel`, and `secret_scan`. A caller cannot remove a required check or substitute a different set. Every required check must be explicitly PASS. Unknown check names are rejected.

**CLI contract:**
- `python tools/governance.py` validates the real status document, both finding registries, their ID/status parity, and the required-check schema. It exits non-zero on structural invalidity. It may report `Phase acceptance: BLOCKED` while valid open findings remain.
- `python tools/governance.py --require-eligible` additionally exits non-zero unless every finding is CLOSED with valid evidence, every mandatory check is PASS, independent review is APPROVED, and owner acceptance is explicitly true.
- CI runs the structural validator on every applicable push and pull request. CI does not run the eligibility mode as a required passing job while the Stage 0 findings are intentionally open; phase eligibility remains a separately invoked fail-closed gate.

**Adversarial coverage:** tests cover empty registries, non-canonical statuses, missing owner/scope, duplicate IDs, invalid closure SHA, missing/invalid test evidence, skipped/vacuous tests, owner-as-verifier, missing/extra/failed mandatory checks, missing independent review/owner acceptance, cross-registry omissions and status drift, and the real CLI behavior against the checked-in Status Register.

**Current disposition:** implementation is on PR #3 only. Exact-head CI must pass after these changes. GOV-FIX-002 remains IN_PROGRESS until that CI result and a separate review of the final diff are recorded. No finding is closed by the presence of the validator itself; no production Batch or phase hand-off is authorized by this change.
