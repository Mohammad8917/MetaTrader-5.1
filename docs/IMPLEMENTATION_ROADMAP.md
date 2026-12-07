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
