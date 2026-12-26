# Dependency, Build, Release and CI Standard

**Repository:** MetaTrader-5.1  
**Status:** Proposed normative engineering standard; configuration, CI execution, and release enforcement are not yet verified.  
**Scope:** Python dependencies, toolchain, compatibility matrix, CI quality gates, package/build reproducibility, versioning, and release integrity.  
**Authority:** This document owns dependency/build/release/CI controls. Python Engineering Standard owns coding conventions and supported Python policy; Testing and Verification owns test design and coverage thresholds; Security and Software Supply Chain owns security review of dependencies and artifacts.

## 1. Dependency management

1. The project MUST use **uv** as the canonical Python environment and dependency manager.
2. Project metadata MUST be defined in `pyproject.toml`, and the dependency lockfile MUST be committed.
3. Runtime, development, test, and build dependencies MUST be separated.
4. Local workflows and CI MUST use the same dependency-resolution policy and install from the committed lockfile in frozen, reproducible mode.
5. Every dependency change MUST record its purpose and material alternatives considered.
6. Every dependency or lockfile change MUST receive a documented review covering maintenance health, supported-Python compatibility, and transitive dependency impact.
7. Dependency changes MUST have integration/compatibility evidence for affected dependencies. Mock-only tests MUST NOT be presented as proof of a real affected integration.
8. Unused dependencies MUST be removed. Direct and transitive dependencies MUST have traceable ownership.
9. Abandoned, unmaintained, or high-risk dependencies require explicit approval before adoption.
10. Exact versions of tools used by mandatory CI gates MUST be pinned or lock-resolved. Tool-version updates require review before acceptance.

## 2. Python compatibility matrix

1. The supported CPython series and minimum version are owned by the [Python Engineering Standard](PYTHON_ENGINEERING_STANDARD.md). This document MUST NOT independently narrow or redefine that range.
2. CI MUST test every supported stable CPython feature series on each applicable required operating system and dependency set, not merely the oldest and newest versions.
3. When a supported interpreter series is added, the CI matrix MUST include it before the support change is accepted.
4. A version is supported only after successful evidence on the relevant operating systems and dependency set, including the required Windows MetaTrader5 runtime path.
5. The project MUST distinguish supported, experimental, unsupported, and end-of-life runtimes. End-of-life interpreters MUST NOT remain in the supported range without an explicit maintenance decision.
6. Prerelease interpreter jobs MAY provide early warning, but MUST NOT replace stable-version support evidence. Unsupported prerelease sub-gates and failures MUST be visible rather than silently skipped.

## 3. CI quality gates

For changes affecting maintained Python code, the applicable CI pipeline MUST:

1. Verify environment and lockfile consistency.
2. Run Ruff formatting and configured lint rules.
3. Run strict Mypy against the complete maintained Python source inventory.
4. Run unit tests and relevant integration/contract tests.
5. Publish and enforce the separate 100.0% executable-line and 100.0% branch coverage gates defined by the Testing and Verification Standard.
6. Run applicable security and dependency audits.
7. Validate package/build outputs.
8. Run the complete supported Python matrix.
9. Run architecture fitness checks wherever architecture constraints exist.

Every mandatory tool and gate MUST have a version-controlled configuration. The inventory MUST identify workflow path, job identifier, status-check context, and the gate implemented. Tool versions, enabled rules, ignored paths, suppressions, exclusions, and disabled checks MUST be reviewable.

A skip, allowed failure, or path exclusion MUST be explicit, narrowly scoped, justified, and visible. It MUST NOT conceal a failing mandatory check or be used solely to make the pipeline appear green.

## 4. Reproducible builds

1. Builds MUST be repeatable from a clean, documented environment.
2. Build inputs, tool versions, lock state, and artifact metadata MUST be recorded.
3. Generated files MUST be distinguishable from maintained source and reproducible from declared inputs.
4. Package imports MUST be stable and package-relative where appropriate.
5. Code MUST NOT depend on the current working directory or a developer-specific absolute path.
6. Release artifacts SHOULD include verifiable provenance/attestation binding each artifact to its exact source commit and build environment. Security and Software Supply Chain Standard owns SBOM and security-specific artifact controls.

## 5. Versioning and compatibility

1. Public packages and APIs MUST have an explicit versioning policy.
2. Breaking changes MUST be documented with migration guidance and a deprecation period. If a deprecation period is not feasible, the release record MUST document why.
3. Each deprecation MUST identify affected APIs, the replacement, the removal target, and associated tests.
4. Runtime and dependency support matrices MUST be published and kept current.

## 6. Release integrity

Release procedures MUST:

1. Define authorized approvers.
2. Identify the exact source commit being released.
3. Record CI evidence for that exact commit.
4. Define artifact creation and identify canonical build inputs.
5. Verify artifact integrity before publication.
6. Record the publication action.
7. Define rollback actions and release-incident handling.

Release artifacts MUST be traceable to their exact source commit and build environment. Manual local builds MUST NOT be represented as reproducible CI releases.

## 7. Acceptance evidence

A versioned delivery evidence bundle MUST link the project metadata, committed lockfile, exact-commit CI runs, supported-version matrix, package build result, relevant security/SBOM/provenance evidence, release checklist, and rollback record.

A configured workflow or documented gate is not proof of execution. No CI, build, compatibility, or release claim may be made without evidence from the exact commit and environment.
