# Implementation Roadmap — Ten-File Delivery

**Repository:** Mohammad8917/MetaTrader-5.1  
**Status:** Proposed execution baseline  
**Owner metadata in source files:** hasanzadeh  
**Project version baseline:** 0.1.0 (proposed)  
**Python support:** CPython 3.13, 3.14, 3.15, and subsequent stable releases; 3.15 support is mandatory. The exact tested interpreter matrix and Windows MetaTrader5 compatibility remain mandatory verification gates. See [Python Engineering Standard](PYTHON_ENGINEERING_STANDARD.md).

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
- `pyproject.toml`: package metadata, version 0.1.0, Python >=3.13 compatibility declaration, dependency groups, and lint/type/test settings consistent with the Python Engineering Standard.
- `.gitignore`: generated files, caches, local terminal data and secret files.
- `.env.example`: names and safe placeholders only.
- `.github/workflows/ci.yml`: supported Python matrix, lint, type-check, tests, dependency-boundary check and secret scanning.
- test package roots and `tests/conftest.py`.
- architecture enforcement configuration (import-linter or equivalent) matching DEPENDENCY_RULES.
- file-header validation test.
- verify the official MetaTrader5 package and complete runtime dependency compatibility on every supported Python series (3.13, 3.14, 3.15 and subsequent stable releases) on the supported Windows runtime; do not claim a version is supported until the full required path passes.

**Gate 0:** CI runs on the branch; Python version and dependencies resolve; no secrets are present; import boundaries are executable; test discovery works. No claim of live MT5 verification at this gate.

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
- Python compatibility with every supported CPython series (3.13, 3.14, 3.15 and subsequent stable releases), subject to the mandatory Windows MetaTrader5 compatibility gate;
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
7. Ruff lint/format using the declared rule families, Mypy with `strict = true`, pytest, and the mandatory 100.0% executable-line plus 100.0% branch-coverage results on every supported Python interpreter.
8. Import-cycle and forbidden-dependency checks.
9. Secret scan and structured-log redaction tests where relevant.
10. Review of full diff, dependency graph, file ownership and documentation.
11. CI green on the exact PR head SHA.
12. For MT5 runtime claims, separate Windows terminal evidence; mocks do not prove live terminal behavior.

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

Permanent branches such as main are retained. The pre-existing governance branch is not automatically deleted by this roadmap; it requires an explicit cleanup action after confirming it contains no unique unmerged work.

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
