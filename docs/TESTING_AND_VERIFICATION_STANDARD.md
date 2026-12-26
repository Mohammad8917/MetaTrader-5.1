# Testing and Verification Standard

**Repository:** MetaTrader-5.1  
**Status:** Proposed normative engineering standard; test execution and enforcement are not yet verified.  
**Scope:** Python and MQL5 unit, component, contract, integration, end-to-end, regression, property, mutation, performance, and security testing.  
**Authority:** This document defines test strategy and verification evidence. Architecture and Dependency Rules retain ownership of module boundaries and dependency constraints.

## 1. Test strategy

1. Test plans MUST derive from approved requirements, public contracts, invariants, failure modes, and risk.
2. The project MUST maintain a test strategy mapping component criticality to test layers and required evidence.
3. Test count and coverage percentages alone do not prove correctness.
4. Every test MUST identify its test layer and the behavior or contract it verifies.
5. A mocked test MUST NOT be presented as proof of a real external integration.

## 2. Required test layers

Select applicable layers for each component and risk:

- **Unit:** deterministic isolated behavior.
- **Component/integration:** real collaboration across component boundaries.
- **Contract:** compatibility of public APIs, ports, adapters, schemas, and external boundaries.
- **End-to-end:** critical user-visible or operational workflows.
- **Regression:** a reproducible test for each fixed defect.
- **Property-based:** invariants across broad input spaces.
- **Mutation:** test sensitivity for critical decision logic.
- **Performance:** latency, throughput, and resource budgets on critical paths.
- **Security:** authorization, validation, isolation, and abuse cases.

Every test MUST have an observable assertion tied to intended behavior and MUST fail when the verified behavior or contract is violated. Tests MUST NOT merely mirror implementation steps or assert mock calls without validating a meaningful outcome.

## 3. Repeatability and test quality

1. Test execution MUST be reproducible from a clean checkout of the exact source commit using declared interpreters, locked dependencies, versioned test data, documented environment inputs, and a recorded invocation.
2. Test names MUST describe the behavior and condition being verified.
3. Fixtures MUST be explicit, deterministic, and understandable. Shared mutable global state SHOULD be avoided unless a documented test-design reason justifies it.
4. Tests MUST NOT rely on arbitrary sleeps for synchronization. Concurrency tests MUST use explicit synchronization primitives or deterministic harnesses.
5. Tests MUST clean up resources even when setup, assertion, or execution fails.
6. Every public behavior and error contract MUST have positive and negative tests.
7. Every requirement MUST map to one or more tests or to an explicitly justified non-test verification method.

## 4. Mandatory coverage thresholds

Every coverage evaluation for maintained, project-owned production code MUST independently report:

- **100.0% executable-line coverage**, and
- **100.0% branch coverage**.

Both thresholds are mandatory. Neither compensates for the other.

1. Coverage scope MUST include all maintained, project-owned production code, including adapters, error handlers, and platform-specific code.
2. The coverage gate MUST run on every supported CPython version in the required CI matrix. Results from one interpreter MUST NOT substitute for another.
3. Only generated artifacts and third-party/vendor code that the project neither authors nor maintains may be excluded. Project-owned production logic MUST NOT be excluded to avoid the threshold.
4. No discretionary coverage waiver or threshold reduction is permitted for maintained, project-owned production code.
5. If code cannot be covered through a valid test, its design MUST be made testable rather than excluded.
6. Coverage MUST NOT be gamed through meaningless assertions, broad exclusions, or test-only execution paths.
7. Coverage MUST be measured against the exact commit under review. Stale reports or reports from another commit MUST be rejected.
8. CI MUST validate that the report accounts for the complete in-scope production source inventory and emits machine-readable and human-readable reports.
9. A 100% line-and-branch result proves execution coverage only. It MUST NOT be represented as proof of correctness or of all possible path combinations.

## 5. Mutation and risk-based verification

1. Critical decision logic MUST receive mutation testing. Surviving mutants MUST be reviewed and resolved or explicitly classified as equivalent with supporting evidence.
2. Mutation thresholds for other high-risk logic MUST be selected according to component criticality and relevant mutation operators.
3. Equivalent mutants and tool limitations MUST be recorded.
4. Risk-based test selection MAY increase test depth; it MUST NOT reduce the mandatory line or branch coverage thresholds.

## 6. MetaTrader and broker integration safety

1. Tests that require a real MetaTrader terminal MUST be explicitly enabled, separately identifiable, and documented with their purpose, prerequisites, and permitted actions.
2. Real-terminal integration tests MUST run only in a controlled Windows environment.
3. Every test, including read-only tests and manually executed acceptance tests, MUST NOT connect to, authenticate against, query, or otherwise interact with a Live/Production trading account.
4. Any test requiring terminal, broker-service, or trading-account connectivity MUST use a dedicated, isolated Demo/Sandbox account and environment designated for testing. Shared/general-purpose Demo accounts and environments linked to Live/Production accounts MUST NOT be used.
5. External actions MUST be deny-by-default and allowed only through a documented, approved per-test action allowlist.
6. Mocks and static repository entries are useful for unit and planning work but do not prove actual terminal or broker integration.

## 7. Test data and evidence

1. Test data MUST be synthetic, minimized, deterministic, and free of account-identifying data or secrets.
2. Golden files MUST have recorded provenance; updates MUST be reviewed as behavioral changes.
3. Test evidence MUST identify the exact commit, interpreter, dependency lock state, environment, command, report, and outcome.
4. A configured but unexecuted test or CI job is not passing evidence.
5. A passing test proves only the behavior it actually exercises. The project MUST NOT generalize a narrow test result into unsupported claims about unrelated requirements or runtime behavior.

## 8. Acceptance gate

A change is ready for acceptance only when all applicable checks pass on the exact commit:

- focused unit tests for normal, boundary, invalid, and failure inputs;
- contract and integration tests for affected boundaries;
- regression tests for fixed defects;
- required property and mutation tests for applicable logic;
- full executable-line and branch coverage thresholds;
- execution across every supported Python interpreter;
- architecture/dependency checks where boundaries change;
- security and secret-handling checks where relevant;
- controlled Windows MT5 integration evidence for claims about real-terminal behavior;
- independent review of failures, limitations, and the complete change set.

No test, coverage, CI, or live-terminal compliance claim may be made without the corresponding run evidence.
