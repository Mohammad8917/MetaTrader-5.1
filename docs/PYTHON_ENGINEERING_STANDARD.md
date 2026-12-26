# Python Engineering Standard

**Repository:** MetaTrader-5.1  
**Status:** Proposed normative engineering standard; implementation and enforcement are not yet verified.  
**Scope:** All maintained Python production code, tests, scripts, build tooling, and Python examples in this repository.  
**Authority:** This document defines Python-specific coding and toolchain requirements. The Architecture, Dependency Rules, Security, and Testing documents retain ownership of their respective detailed domains.  
**Change control:** Changes to this standard require an explicit review of compatibility, toolchain impact, and affected repository controls. Requirements must not be silently weakened.

## 1. Supported Python versions

1. The minimum supported CPython version is **3.13**.
2. The required supported series are **3.13, 3.14, and 3.15**. Python 3.15 support is mandatory, not optional or deferred.
3. The project MUST evaluate and support each subsequent stable CPython release. The supported range MUST NOT be silently narrowed, and the minimum MUST NOT be lowered below 3.13.
4. The CI compatibility matrix MUST exercise every declared supported CPython series. A pass on one interpreter does not establish compatibility on another.
5. The full runtime dependency stack, including the Windows MetaTrader5 integration, MUST be verified on each supported interpreter before compatibility is claimed. If an upstream package or platform limitation blocks a version, the project MUST record the exact blocker and resolve it through an approved technical decision; it MUST NOT label the version fully supported while the required runtime path is unavailable.
6. Python-version changes require a documented compatibility assessment covering dependencies, Windows support, build/install behavior, tests, and migration impact.

## 2. Canonical toolchain

The canonical Python toolchain is:

- **uv** for environment and dependency management.
- **Ruff** for linting and import sorting.
- **Ruff Formatter** for formatting.
- **Mypy** as the canonical static type checker, with `strict = true`.
- **pytest** for automated testing.
- **pre-commit** may provide fast local checks; CI remains authoritative.

Tool versions MUST be pinned or lock-resolved in repository configuration. Local and CI workflows MUST use the same declared tool versions and dependency-resolution policy. Tool upgrades require review and successful verification.

### 2.1 Ruff rule families

Ruff MUST explicitly enable the following rule families unless a narrowly scoped, reviewed exception is recorded:

`E,W,F,I,B,C4,UP,ARG,SIM,TCH,S,RUF`

Project-wide or file-wide ignores MUST NOT be introduced casually. Every suppression MUST be narrow, justified, and reviewable. Security-rule suppressions require security review.

### 2.2 Mypy

Mypy MUST run with `strict = true` for maintained application code. Type-check suppressions MUST be narrow, justified, and linked to the exact affected expression or line. Broad file- or project-wide suppression is prohibited without explicit owner approval and documented rationale.

## 3. Required Python coding practices

1. Public functions and methods MUST declare complete parameter and return type annotations.
2. Data models SHOULD use `dataclass` where a dataclass accurately represents the domain and does not obscure required validation or lifecycle behavior.
3. Filesystem paths MUST use `pathlib.Path` rather than ad hoc `os.path` manipulation.
4. f-strings SHOULD be used for ordinary string interpolation. They MUST NOT be used to construct SQL, shell commands, or other executable/query syntax from untrusted input; use parameterized or structured APIs.
5. `Literal` SHOULD be used for bounded string/value sets where it improves the contract.
6. Files, locks, sessions, and other resources MUST use deterministic context-managed or explicit lifecycle handling.
7. Functions, classes, and modules MUST have one clear primary responsibility, cohesive behavior, and explicit boundaries.
8. Validation MUST occur at external and untrusted input boundaries. Public contracts MUST make units, nullability, ranges, and failure behavior explicit.
9. Prefer simple, testable designs. New abstractions, frameworks, generic layers, and speculative extension points require a demonstrated need.

## 4. Prohibited coding patterns

The following patterns are prohibited in maintained Python code:

- Mutable default arguments, such as `items=[]`.
- Bare `except:` handlers.
- Silent exception swallowing, including `except: pass`.
- Wildcard imports, such as `from module import *`.
- Equality comparisons to `None`, such as `value == None`; use identity checks.
- Suppressing type or lint errors broadly instead of correcting the underlying issue.
- Hidden global mutable state used as an undocumented dependency.
- Resource acquisition without a deterministic release or shutdown path.

## 5. Verification and adoption

A Python change is reviewable only when applicable formatting, lint, type-check, and test controls have been run against the exact change. The review record MUST identify the commit, interpreter version(s), commands, environment, and results.

A written rule or configured tool is not proof that enforcement has run. The project MUST NOT claim Python-version compatibility, static-analysis compliance, or test success without evidence from the relevant interpreter and exact commit.

Existing code is brought into compliance incrementally when materially changed; a repository-wide mechanical rewrite solely to create the appearance of compliance is discouraged. Security-sensitive paths, public APIs, and high-risk components receive priority.

## 6. Relationship to other project documents

- [Architecture](ARCHITECTURE.md) owns module boundaries, responsibility, and architecture decisions.
- [Dependency Rules](DEPENDENCY_RULES.md) owns dependency direction and cross-module communication.
- [Implementation Roadmap](IMPLEMENTATION_ROADMAP.md) owns delivery sequencing and batch gates.
- Testing requirements and coverage gates are defined in [Testing and Verification Standard](TESTING_AND_VERIFICATION_STANDARD.md).

Where a Python-specific rule appears to conflict with a specialist project contract, the exact clauses and impact MUST be reviewed and resolved before implementation. No reference in this document authorizes bypassing a stricter applicable security, architecture, or testing control.
