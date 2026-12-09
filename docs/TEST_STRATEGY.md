# Test Strategy and Evidence Policy

**Repository:** MetaTrader-5.1  
**Status:** Normative test and acceptance policy  
**Python target:** 3.13.17

## 1. Evidence classes

Every claim must be assigned exactly one evidence class:
- **Static:** source, manifest, schema, dependency graph or configuration inspection.
- **Unit:** isolated deterministic behavior with controlled inputs.
- **Contract:** conformance to a public DTO, protocol, port or schema.
- **Integration:** two or more real project components crossing a documented boundary.
- **Environment:** install/import/OS/runtime compatibility evidence.
- **Live terminal:** behavior observed against a real Windows MetaTrader 5 terminal and intended chart.
- **Independent review:** a reviewer who did not author the changed implementation checks the complete diff and evidence.

Mocks prove only the behavior of the code under test against the mock contract. They do not prove MT5, MQL5, broker, terminal, or native chart behavior.

## 2. Stage 0 tests

Stage 0 must prove:
- project metadata parses and declares the exact Python target;
- the Bridge envelope and common command-payload JSON Schemas validate and reject malformed, unknown, and unsafe fields;
- test discovery runs and does not pass vacuously;
- lint, formatting and static type checks run on the support code;
- Python dependency-boundary rules execute against all tracked production Python files;
- manifest has 189 unique production paths in 19 batches with exact batch sizes;
- README target production inventory equals Manifest inventory;
- actual Git production paths equal the union of explicitly accepted batches in IMPLEMENTATION_STATUS.json;
- all production Python files that exist have the mandatory metadata header;
- .env.example contains placeholders only and .gitignore excludes real secret files;
- Gitleaks scans the current change and the complete fetched Git history across all refs; any false-positive exception is fingerprint-specific and documented in `docs/SECURITY_SCAN_ALLOWLIST.md`;
- Windows CI installs and imports the pinned MetaTrader5 wheel on CPython 3.13.17;
- `main` has an enforced ruleset requiring independent review and all three CI checks; the settings are verified in GitHub rather than assumed from workflow configuration;
- legacy tests, branches and PRs are inventoried separately; no executable legacy tests are counted as passing when none exist.

Stage 0 does not prove a live terminal connection, chart object execution, or trading behavior.

## 3. Per-batch test obligations

Each production file must have focused tests for normal, boundary, invalid, and failure cases. Every public contract change needs contract/conformance tests. Cross-module behavior needs integration tests. Every fixed defect needs a regression test that fails before the fix and passes after it.

Test names must state the behavior under test. Avoid tests that only assert an object exists, a function returns a non-null value, or a mock was called without checking the contract result.


### Mandatory Windows Python toolchain gate after every ten-file production batch

After exactly ten production files in a full batch have been implemented, the batch MUST be validated on a real Windows environment before it can be accepted or the next batch can begin. The required Python-specific toolchain is exactly:

- `python-checkup` — Python project health checks (Ruff, mypy, Bandit, Radon, Vulture and deptry).
- `harrow-code` — Python-only static analysis; invoke its documented `harrow` command.
- `pyscn` — structural static analysis of Python source.
- `Ruff` — Python linting and formatting.

The following previously proposed tools are explicitly excluded from this gate because they are not Python-specific or their identity/purpose was ambiguous for this project: `polyscan`, `omen`, `mehen`, `neuroverse`, and `fallow`. They must not be installed or invoked as part of this required gate.

For each retained tool, record its canonical project/publisher URL, exact package and executable identity, pinned version, verified Windows installation source, exact invocation, exit code, and complete relevant output. The current tool identity is sufficiently specific to retain it, but this does NOT mean its Windows execution has already been tested. If a retained tool's Windows support, install path, pinned version, invocation or result cannot be established, mark the batch gate **BLOCKED** and stop; do not silently skip it or substitute another package.

The evidence record for each batch must bind all four results to the same batch number, Windows host/environment, CPython 3.13.17 environment, dependency lock, branch and exact commit SHA. A result from Linux, a different commit, a different batch, or an unpinned tool version does not satisfy this gate. All four tools must complete successfully and the evidence must be reviewed and accepted by the owner before the next batch is authorized. A partial batch or the final nine-file remainder must follow an explicitly recorded owner-approved equivalent gate; it must never be treated as an automatic exception.

This requirement is additive to the unit, contract, integration, regression, architecture, security and CI checks above; it does not replace them. The Windows wheel install/import CI job is not a substitute for these per-batch tool runs.

## 4. Legacy regression sweep — final approval stage

Before final acceptance of this engineering stage, inventory all pre-existing/legacy tests, scripts, docs, branches, PRs, and compatibility assumptions. For each item record:
- exact path/ref/identifier and immutable SHA where applicable;
- original purpose and feature/behavior protected;
- whether still authoritative, superseded, duplicate, obsolete, or unresolved;
- the replacement test or evidence, if superseded;
- execution command/environment and exact result;
- whether it can be safely retired.

Run relevant legacy tests before cleanup. A legacy item may be retired only when its behavior is covered by an accepted replacement test or its obsolescence is evidenced and explicitly approved. Preserve source/history/evidence needed for auditability. Do not delete a test merely because it is old or failing; investigate and resolve the failure first.

## 5. Final cleanup order

1. Freeze the candidate branch head and record its SHA.
2. Run the complete new Stage 0 suite and all relevant legacy regression tests.
3. Review failures and classify each as product defect, obsolete expectation, environment limitation, or test defect.
4. Repair the code/tests or document an explicit owner-approved disposition.
5. Re-run the complete suite after all changes.
6. Reconcile old branches/PRs only after comparing their unique commits and content against main.
7. Remove only confirmed obsolete temporary branches/artifacts; never rewrite or erase the main history.
8. Verify repository tree, manifest, status register, branch refs, open PRs and CI at the exact final SHA.
9. Record cleanup evidence and independent review.
10. Keep the next production batch blocked until the owner accepts the final evidence package.

## 6. Required evidence record

Each test record must include command, OS, Python version, dependency lock/version, branch, exact commit SHA, start/end result, and CI run URL where applicable. A green run on a different commit does not validate the current PR head.
