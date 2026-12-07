# Implementation Roadmap — Ten-File Delivery

**Repository:** Mohammad8917/MetaTrader-5.1  
**Status:** Proposed execution baseline  
**Owner metadata in source files:** hasanzadeh  
**Project version baseline:** 0.1.0 (proposed)  
**Python target:** 3.13.17 (owner-specified); Windows MetaTrader5 wheel compatibility remains a mandatory verification gate.

## 1. Delivery contract

The project is implemented in dependency order. Each production batch contains 10 named files, fully implemented and verified before merge. Exactly one batch may be active at a time; the next batch is prohibited until the prior batch is merged, all checks are complete, and its branch is verified at exactly 0 ahead / 0 behind against main. Test/configuration/documentation files are supporting work and do not count toward the ten production files.

No stage is considered complete merely because files exist. A batch cannot merge with failing tests, unresolved review findings, missing ownership, unapproved dependencies, or unverified behavior. The final batch may contain fewer than ten files if the production inventory ends with a remainder.

The revised production inventory is 189 files in 19 dependency-ordered batches (18 full batches and a final batch of 9). The exact allocation is in [FILE_MANIFEST.md](FILE_MANIFEST.md). The chart-native visual analyst and live data-source policy are normative requirements. The README tree remains the canonical proposed repository layout.

## قانون توقف و همسانی اجباری شاخه‌ها (قفل بین‌مرحله‌ای)

این قانون برای تمام مراحل، Batchها و PRها اجباری و غیرقابل‌چشم‌پوشی است:

1. در هر لحظه فقط یک Batch تولیدی می‌تواند در حال اجرا یا بازبینی باشد؛ Batch بعدی تا بسته‌شدن کامل مرحله جاری ممنوع است.
2. پیش از آغاز هر Batch، شاخه آن باید از آخرین main ساخته شده باشد و مقایسه GitHub باید دقیقاً 0 ahead / 0 behind را در نقطه شروع نشان دهد.
3. پس از تکمیل Batch، تمام تست‌ها، کنترل معماری، بازبینی مستقل و معیارهای پذیرش باید موفق باشند؛ سپس PR همان Batch ادغام می‌شود.
4. بعد از ادغام، شاخه مرحله باید با main مقایسه شود و فقط در صورت 0 ahead / 0 behind، برابری SHAها، نبود PR بازِ متعلق به همان Batch و ثبت شواهد، مرحله بسته محسوب می‌شود.
5. اگر حتی 1 commit جلوتر یا 1 commit عقب‌تر باشد، اختلاف فایل/درخت وجود داشته باشد، CI ناموفق/درحال اجرا باشد یا PR باز بماند، وضعیت مرحله «متوقف» است و آغاز Batch بعدی ممنوع است.
6. اصلاح اختلاف باید با بررسی commitها و علت واگرایی انجام شود؛ حذف commit، force-push، بستن صوری PR یا نادیده‌گرفتن اختلاف راه‌حل قابل‌قبول نیست.
7. در هر انتقال مرحله، README.md، درخت واقعی Git، FILE_MANIFEST.md و شماره Batch باید 100٪ از نظر مسیرهای تولیدی و تخصیص بسته‌ها منطبق باشند. هر اختلاف، حتی یک مسیر، Gate را می‌بندد.
8. شمارش ahead/behind فقط تعداد commitهای متمایز در مقایسه دو ref است، نه تعداد فایل یا نقص. معیار نهایی، همسانی refها و شواهد Git است.

**قاعده قطعی:** هیچ مرحله‌ای به دلیل فشار زمانی، آماده‌بودن بخشی از کد یا وجود فایل در درخت، حق عبور از این قفل را ندارد.

## 2. Stage 0 — Engineering foundation (before production Batch 01)

Create and verify the support layer:
- `pyproject.toml`: package metadata, version 0.1.0, Python ==3.13.17 target constraint, dependency groups, lint/type/test settings.
- `.gitignore`: generated files, caches, local terminal data and secret files.
- `.env.example`: names and safe placeholders only.
- `.github/workflows/ci.yml`: supported Python matrix, lint, type-check, tests, dependency-boundary check and secret scanning.
- test package roots and `tests/conftest.py`.
- executable Python import-boundary checker matching DEPENDENCY_RULES, plus a validator for Manifest/README/accepted Git inventory.
- file-header validation test and machine-readable accepted-batch register.
- versioned logical Bridge protocol contract and explicit transport ADR gate.
- verify the official MetaTrader5 CPython 3.13 Windows wheel installs and imports under Python 3.13.17. This does not prove a live terminal connection or native chart behavior.

**Gate 0:** CI runs on the exact branch head; Python version and dependencies resolve; the pinned Windows MetaTrader5 wheel installs/imports; no secrets are present; import boundaries are executable; target inventory and actual accepted Git inventory validate; test discovery runs non-vacuously; secret scanning is green. No claim of live MT5 verification at this gate.

## 3. Production batches — bottom-up order

Batch 01 is explicitly enumerated in FILE_MANIFEST: Core public boundary, shared contracts, error/status vocabulary, event envelope, event transport, dispatcher and the initial MT5 adapter boundary.

Subsequent batches use the exact paths and order in FILE_MANIFEST. The dependency layers are:

1. Core and MT5 connection/terminal lifecycle.
2. Symbol metadata and normalized market data/time semantics.
3. Market Watch and Market Depth acquisition.
4. Native MT5 indicators, chart tools and graphical-object lifecycle.
5. Economic calendar, account facts, trade history.
6. Python/MQL5 bridge, after BRIDGE_PROTOCOL.md is approved.
7. Pure analysis algorithms and evidence provenance.
8. Signal decision and lifecycle.
9. Chart presentation and Telegram delivery.
10. Persistence, migrations and recovery.
11. Monitoring, alert policy and health.
12. Backtesting, replay and evaluation.
13. Composition roots, probes, integration, regression and property acceptance.

The manifest is authoritative for file-to-batch assignment; the layer list above describes dependency ordering, not permission to skip manifest slots.

## 4. Per-file engineering contract

Every production file must declare:
- project and fully-qualified module name;
- module version, aligned to project version 0.1.0;
- author exactly `hasanzadeh`;
- Python 3.13.17 target (subject to the Windows MetaTrader5 compatibility gate);
- one responsibility and explicit non-goals;
- public API;
- allowed and forbidden dependencies;
- input/output contract and side effects;
- failure semantics, logging/redaction obligations;
- exact test paths.

Python files use the header template in FILE_MANIFEST. MQL5 uses equivalent block-comment metadata. SQL files use leading SQL comments. No file may claim an individual version that conflicts with the project version.

## 5. Dependency and ownership rules

- Core is dependency-inward: no imports from MT5, analysis, signals, chart, Telegram, storage, monitoring or backtesting.
- MT5 adapters may depend on Core contracts; analysis and signals never import MT5 implementations.
- Analysis is pure with respect to terminal/network/database I/O.
- Signals consume analysis/evidence public outputs; analysis never imports signals.
- Chart presentation consumes approved output contracts; native object lifecycle remains owned by mt5.graphical_objects.
- Monitoring owns alert policy; Telegram owns delivery.
- Storage owns persistence mechanics, not domain transitions.
- Scripts are composition roots only.
- Cross-module dependencies use public APIs, typed DTOs/protocols or versioned events; no private imports, hidden globals or circular dependencies.
- Every new dependency requires a manifest/matrix update and tests.

## 6. Batch verification gate

A batch must provide all of the following before PR approval:

1. Exactly the manifest's production files for that batch; no unapproved extra paths.
2. Complete implementation; no TODO-only, pass-only or placeholder modules.
3. Focused unit tests for normal, boundary, invalid and failure inputs.
4. Contract/conformance tests for every public boundary changed.
5. Integration tests where an actual module boundary is crossed.
6. Regression and feature-preservation evidence.
7. Ruff (lint/format), static typing and pytest results.
8. Import-cycle and forbidden-dependency checks.
9. Secret scan and structured-log redaction tests where relevant.
10. Review of full diff, dependency graph, file ownership and documentation.
11. CI green on the exact PR head SHA.
12. For MT5 runtime claims, separate Windows terminal evidence; mocks do not prove live terminal behavior.


### Mandatory Windows Python toolchain acceptance gate — every completed batch

When the ten production files allocated to a full Batch are complete, the batch MUST undergo a separate Windows verification gate before acceptance. The complete required toolchain is exactly: `python-checkup`, `harrow-code` (command: `harrow`), `pyscn`, and `Ruff`. These are retained because their documented purpose is Python project health/static analysis or Python linting/formatting.

The previously proposed `polyscan`, `omen`, `mehen`, `neuroverse`, and `fallow` are excluded: they are not Python-specific for this gate or their identity/purpose was ambiguous. Do not install or run them as required project tools.

For each retained tool, record the canonical publisher/project, exact package/executable, pinned version, verified Windows installation source, invocation, exit code and relevant output. A name-only package guess is prohibited. Although the tool identities are now specified, Windows execution remains unproven until actually run. An unavailable, unsupported, unpinned or failing tool is a hard BLOCKER; do not skip it or proceed on the strength of Linux CI. Run all four against the same batch SHA in the Windows CPython 3.13.17 environment, retain logs/artifacts, and obtain explicit owner acceptance of the complete evidence package. Only then may that batch be marked accepted and the next Batch be started.

Ruff is required in this Windows gate in addition to any existing CI lint/format jobs. The toolchain gate supplements, and does not replace, focused tests, contract/integration/regression tests, architecture/dependency checks, secret scanning, independent review or exact-HEAD CI. For the final nine-file remainder, record an owner-approved equivalent scope and evidence; do not silently waive the gate.

## 7. Branch and merge lifecycle

For each batch:
1. Create one branch from the latest main.
2. Implement only that batch and its supporting tests/config/docs.
3. Run all checks and record exact command, environment, commit SHA and results.
4. Open one PR; no unrelated changes.
5. Review the complete diff and CI at the exact head SHA.
6. Merge only after all gates pass.
7. Verify main contains the expected commit and file set.
8. Delete the completed batch branch and close any superseded PR.
9. Confirm no open PR or unfinished batch branch remains before starting the next batch.

Permanent branches such as main are retained. The pre-existing governance branch is not automatically deleted. At the final Stage 0 approval gate, compare its unique commits and file contents against main, run relevant regression coverage, preserve any unique work/evidence, and only then retire the obsolete branch if it has no remaining unique value.

## 8. Stop conditions

Stop the batch; do not defer the defect if:
- any test or CI check fails;
- a file has multiple owners or unclear responsibility;
- an undocumented dependency appears;
- a contract is ambiguous or incompatible;
- a feature is removed or weakened;
- a security or redaction test fails;
- the batch differs from the manifest without approved change control;
- live behavior is claimed without the required environment evidence.

## 9. Definition of done

A batch is complete only when all its production files are implemented, tested, reviewed, CI-verified, merged, post-merge checked, and its temporary branch is deleted. A phase with unresolved findings is not complete.

## 10. Current status

At the time this roadmap is proposed, the repository contains governance documentation only. No production implementation, test suite, Python project configuration, MQL5 implementation, or CI enforcement is claimed as present. All manifest entries remain planned until evidence proves otherwise.


## 11. Chart-native analyst acceptance gate

Before the first implementation batch that touches chart analysis or drawing, the supporting contract/test layer must establish:
- selected-chart identity, symbol, timeframe, visible range and immutable snapshot contracts;
- explicit provisional versus confirmed swing/structure annotations;
- measurable trend-strength/weakness criteria with explainable evidence;
- support/resistance, trendline, BOS/CHoCH, entry/invalidation/stop/target DTOs;
- drawing commands with stable IDs, ownership namespace, evidence references and idempotent reconciliation;
- preservation of user-created chart objects;
- actual Windows MT5 integration evidence that drawings appear and update on the intended chart;
- proof that live analysis has no external market-price fallback.

A chart rendering test with mocks is necessary but insufficient for native MT5 acceptance. No claim of human-equivalent judgment or guaranteed trading performance is permitted; acceptance is based on explicit rules, observable behavior and evidence.


## 12. Bridge transport prerequisite

The logical message contract is defined in `docs/BRIDGE_PROTOCOL.md`. The concrete transport is deliberately not selected by implication. Before the bridge production batch, an owner-approved ADR must compare MQL5-compatible local TCP and OS-local IPC alternatives, define framing, authentication/key handling, loopback restriction, terminal allow-list setup, timeouts, backpressure, reconnect/replay behavior, and provide a working Windows proof of concept. The bridge batch is blocked until this ADR and its contract/security tests are accepted.


### Stage 0 closure order — hard dependency sequence

The next actions are strictly ordered and must not be bypassed:

1. A repository Owner/Admin configures and verifies the `main` ruleset: pull requests required; at least one approval from someone other than the author; stale approvals dismissed; conversations resolved; strict up-to-date branch; all three named CI checks required; force-push and branch deletion blocked; no bypass actor.
2. An independent reviewer (not the author) reviews the complete PR #3 diff and its exact-head CI/evidence. All review findings must be resolved and the approval must be recorded on PR #3.
3. Only after steps 1 and 2 are verified may the final legacy regression review and cleanup stage begin. Inventory and execute relevant old tests, reconcile old branches/PRs and unique commits, classify failures, preserve unique evidence, and obtain explicit owner approval before any retirement/deletion.
4. Re-run the complete new and relevant legacy regression suite after any approved cleanup, then verify the exact final candidate SHA, refs, PRs, repository tree, manifest, status register and CI.
5. Only after the final evidence package is independently reviewed and owner-accepted may a decision be made to authorize Batch 01. No production batch may start before that authorization.

Ruleset configuration and independent PR review are external owner/reviewer actions; documentation or a green CI run does not satisfy them. No branch, test, PR or history cleanup is authorized before step 3.

## 13. Final legacy regression and cleanup stage

Legacy tests and compatibility artifacts are not cleaned up early. At the final approval stage for this engineering foundation: inventory all old tests/scripts/docs/branches/PRs; execute relevant legacy tests against the candidate SHA; classify every failure; prove replacement coverage before retiring obsolete tests; compare all unique commits on old branches; then remove only confirmed obsolete temporary refs/artifacts. Preserve main history and audit evidence. Re-run the complete new and legacy test suites after cleanup. The next production batch remains blocked until this complete evidence package is reviewed and accepted.

## 14. Current engineering status

Stage 0 is being engineered on an isolated branch. It is not complete until the exact-HEAD CI, Windows package install/import, manifest/actual-tree validator, architecture checker, secret scan, Stage 0 tests, legacy regression sweep, cleanup review and independent final review all pass. No production Batch is active or accepted.


## 15. Non-transferable phase debt — mandatory zero-carryover gate

This rule is normative for Stage 0, every production Batch, every phase, every PR, and every hand-off. It is stricter than merely finishing the planned files or obtaining a green CI run.

### 15.1 Absolute rule

A phase or Batch MUST NOT be declared complete, accepted, merged as an accepted delivery, or used as the basis for starting the next phase while any item attributable to it remains unresolved, unverified, unowned, undocumented, or awaiting evidence. No debt may be transferred, deferred, relabelled, hidden in a later Batch, or treated as an informal follow-up.

The next phase is authorized only after the current phase has reached a verified zero-carryover state: every in-scope requirement and acceptance criterion is satisfied; every required check has passed on the exact candidate SHA; all findings have a recorded disposition; and no unresolved current-phase debt remains.

A partially complete Batch is still incomplete. Passing most tests, completing most files, having a green subset of CI jobs, or reaching a schedule milestone never permits progression.

### 15.2 What counts as phase debt

The following are debt when they concern the current phase, its deliverables, changed behavior, dependencies, or acceptance evidence:

1. **Implementation debt:** missing or partial behavior; TODO/pass/placeholder code; unfinished error paths; unsafe defaults; incomplete validation; undocumented side effects; feature regressions or weakened behavior.
2. **Test debt:** missing required tests; failing, skipped, xfailed, disabled, flaky, vacuous, or non-discovered tests; untested boundary/failure cases; missing contract, integration, regression, property, security, or platform tests required by the gate.
3. **Architecture/dependency debt:** unresolved ownership; ambiguous public contracts; open decisions that affect the phase; forbidden or undocumented dependencies; cycles; hidden coupling; unapproved forward dependencies; inconsistent dependency rules.
4. **Security/privacy debt:** exposed or insufficiently redacted data; secret-scan findings; unverified allowlists; missing threat/permission checks; unsafe logging; unproven provenance where required.
5. **Data/protocol debt:** schema mismatch; undocumented field/time/unit/identity semantics; incompatible versions; missing validation; unsafe coercion; unresolved retry/idempotency/replay behavior.
6. **Documentation/governance debt:** stale or contradictory README/Manifest/roadmap/status records; missing ownership or traceability; incomplete change records; unresolved review comments; missing required approvals.
7. **Build/tooling/CI debt:** failed, skipped, pending, unsupported, unpinned, or unavailable required tools; unverified platform behavior; missing exact-SHA evidence; inconsistent local and CI commands.
8. **Operational/runtime debt:** behavior claimed without required real-environment evidence; missing lifecycle/recovery/shutdown checks; unverified terminal/bridge/native chart behavior where required.
9. **Repository/inventory debt:** unexpected files; missing expected files; README/Manifest/Git/accepted-batch divergence; stale or open PRs/branches prohibited by the current gate; unexplained commit divergence.
10. **Evidence debt:** a claim without reproducible command, environment, exact commit SHA, result, artifact/log, reviewer or source; evidence from another SHA or environment presented as if it verified the candidate.

The list is not exhaustive. Any unresolved condition that can affect correctness, safety, security, compatibility, maintainability, reproducibility, or the validity of the phase acceptance is a blocker even if it has not yet been assigned a label.

### 15.3 Required debt and finding ledger

For each phase, maintain a reviewable ledger tied to the exact candidate SHA. Every finding must record at least:
- stable finding ID;
- originating phase/Batch and discovery source;
- affected file, contract, requirement, behavior, test, or evidence;
- reproducible description and severity/impact;
- accountable owner;
- required corrective action;
- acceptance test or evidence that will prove resolution;
- current state and the exact resolving commit/SHA;
- reviewer/owner disposition where required.

A finding is not resolved by changing its status text, moving it to another document, closing an issue, suppressing a test, adding an unjustified allowlist, or assigning it to a future Batch. Resolution requires the correction plus successful verification. A rejected/non-applicable finding requires a written evidence-based rationale and authorized reviewer/owner disposition; it must not conceal a real defect.

### 15.4 Zero-carryover exit criteria

Before a phase can pass its exit gate, all of the following must be true:

1. Every in-scope requirement, file, interface, and acceptance criterion is mapped to implementation and verification evidence.
2. Every planned deliverable is complete; no placeholder or partial implementation is accepted as complete.
3. All required unit, boundary, invalid-input, failure-path, contract, integration, regression, feature-preservation, security, architecture, and platform tests have run as applicable and passed.
4. No required test is skipped, xfailed, disabled, flaky, silently excluded, or vacuous. Any technically unavoidable exclusion must be explicitly permitted by the governing test policy and cannot replace a required acceptance test.
5. All mandatory linters, formatters, type checkers, static analyzers, scanners, and platform-specific tools have run successfully on the same exact candidate SHA, with pinned versions and retained outputs.
6. CI is complete and green on the exact candidate SHA; a green run on a parent, sibling, earlier commit, or merely similar tree does not count.
7. All review comments, requested changes, contract conflicts, architecture decisions, and ownership questions that affect the phase are resolved and recorded.
8. Security, data handling, dependency direction, side effects, compatibility, and feature preservation have been checked against the approved requirements.
9. README, Manifest, actual Git tree, accepted-batch register, status register, and branch/PR state agree exactly under the repository's inventory rules.
10. Every finding in the phase ledger has a verified resolution or a formally justified non-applicability disposition; the unresolved blocking count is zero.
11. Required independent review and explicit owner acceptance are recorded where the applicable gate requires them.
12. The phase closure report identifies the exact SHA, environment, commands, results, artifacts, known limitations, and the zero-open-debt conclusion.

Failure of any applicable criterion means BLOCKED. The phase remains open; work stays on that phase's branch/scope until corrected and reverified. The next phase must not start.

### 15.5 No carryover and no disguised exceptions

- "Fix later", "known issue", "low priority", "non-critical", "temporary", "follow-up", "future cleanup", "covered by a later Batch", and schedule pressure are not acceptable reasons to carry current-phase debt forward.
- A defect cannot be reclassified as out-of-scope merely to pass a gate. Scope is determined by the approved requirements, affected interfaces, dependency graph, and impact analysis.
- A genuinely independent item outside the phase may remain in a separate backlog only if evidence shows it does not affect the current deliverable, its contracts, safety/security, test validity, downstream dependencies, or acceptance. It must have an owner, rationale, and explicit boundary. It is not permission to defer an in-scope defect.
- No waiver may be used for a failed mandatory test, unresolved security issue, broken contract, unowned responsibility, missing required evidence, or defect that invalidates acceptance. Any change to acceptance criteria requires formal owner-approved change control before the gate is evaluated; it cannot be retroactively relaxed to turn a failure into a pass.
- A tool or environment being unavailable is a blocker when that tool/environment is mandatory. It is not a pass and cannot be silently replaced by an easier environment.
- Documentation of a blocker does not resolve it. A green check that does not cover the affected behavior does not resolve it.

### 15.6 Reopening a phase after a later discovery

If a defect, omission, security issue, contract incompatibility, or invalid evidence is discovered after a phase was accepted, immediately stop progression in any dependent phase. Perform an impact analysis across the originating phase and every downstream consumer, contract, artifact, and test. Reopen the earliest affected phase, correct the root cause, rerun its required verification, and rerun all affected downstream regression/contract/integration checks. Previously recorded acceptance is not evidence that remains valid after its basis is disproven.

### 15.7 Mandatory transition record

The transition to the next phase requires a written gate record containing:
- phase/Batch identifier and exact source/target SHA;
- complete requirement-to-evidence and file-to-test traceability;
- full test/tool/CI matrix with versions, commands, exit codes, and artifact references;
- complete findings ledger and explicit zero unresolved in-scope debt;
- resolved review threads and required independent approval;
- inventory/ref/PR/branch comparison;
- owner acceptance and explicit authorization to start the next phase.

No transition may be inferred from silence, elapsed time, a merged PR, or a passing subset of checks.

**Non-negotiable decision:** unresolved current-phase debt = phase not complete = next phase prohibited. Zero-carryover is a release gate, not an aspiration.


## 12. Machine-enforced phase debt closure

The normative hand-off rule is implemented by `tools/governance.py`. At a formal phase-closure attempt, run:

```bash
python tools/governance.py --require-eligible
```

The command must remain BLOCKED while any in-scope finding is unresolved, any required check is not PASS, the independent review is absent, or explicit owner acceptance is missing. A finding marked CLOSED is invalid without a resolving commit SHA, executed non-vacuous test evidence (positive collected count; zero skipped/xfail/xpass/flaky), and an independent verifier passing the same SHA. This command is a phase-closure gate, not a requirement that every remediation PR immediately close the entire stage.
