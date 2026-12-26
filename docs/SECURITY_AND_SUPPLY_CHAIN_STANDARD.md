# Security and Software Supply Chain Standard

**Repository:** MetaTrader-5.1  
**Status:** Proposed normative engineering standard; implementation and enforcement are not yet verified.  
**Scope:** Python, MQL5, configuration, local files, IPC, terminal/broker integration, dependencies, builds, tests, and release artifacts.  
**Authority:** This document owns detailed security and software-supply-chain controls. Dependency Rules owns dependency direction and communication boundaries; Testing and Verification owns test strategy and coverage gates.

## 1. Security model and trust boundaries

1. Security MUST be considered throughout requirements, architecture, implementation, testing, deployment, and operations.
2. Every externally reachable or privileged boundary MUST have a risk-proportionate threat model identifying assets, trust boundaries, actors, attack paths, mitigations, residual risks, and accountable owners.
3. User input, files, environment values, IPC messages, terminal data, network payloads, plugin responses, and persisted records MUST be treated as untrusted until validated.
4. Untrusted data MUST be validated at each applicable boundary for structure, type, size, encoding, range, and allowed values.
5. Identity and authorization MUST be established before protected data or actions are accepted. Validation is not authorization.
6. Security-sensitive operations MUST deny by default, use explicit allowlists and least privilege, and fail closed when required identity, authorization, validation, or security context cannot be established.
7. Resource consumption at untrusted boundaries MUST be bounded.

## 2. Secrets and sensitive data

1. Ordinary configuration files MUST NOT contain secrets. Secrets MUST be injected through an approved secret-management mechanism.
2. Secrets MUST NOT be committed to tracked files or repository history, including source, configuration, fixtures, and tests.
3. Secrets and sensitive account/user data MUST NOT appear in logs, screenshots, crash reports, documentation, or build/release artifacts.
4. Redaction MUST occur before sensitive data is persisted to logs or exposed in outputs and evidence.
5. Access to sensitive data and logs MUST be restricted to authorized roles. Collection and retention MUST be minimized and justified.
6. Evidence artifacts MUST be checked for account identifiers, tokens, personal data, and proprietary payloads before publication.
7. Test environments MUST NOT receive credentials capable of authenticating to a Live/Production trading account. Demo/Sandbox credentials must be isolated and unable to authenticate to production accounts.
8. Deployed systems MUST define secret access scope, rotation, and revocation.

## 3. Dangerous execution and deserialization

1. Maintained application code MUST NOT use `eval`, `exec`, `os.system`, `shell=True`, unsafe dynamic imports, or construct shell commands from untrusted input. Any exceptional use requires prior security review and documented justification.
2. Subprocess invocation MUST use a fixed, trusted executable and an argument array with `shell=False`. Executable paths MUST be checked against an explicit trusted-executable allowlist; user-controlled arguments require strict validation and allowlisting.
3. Untrusted YAML MUST use safe parsing such as `yaml.safe_load` and MUST be validated against an explicit schema.
4. Untrusted `pickle`, `marshal`, unsafe object hooks, and equivalent executable deserialization MUST NOT be used.
5. All other untrusted structured data MUST be schema-validated after safe parsing and before acceptance or use.
6. The `secrets` module MUST be used instead of `random` for authentication material, security tokens, challenges, and unpredictable security identifiers.

## 4. Injection and filesystem safety

1. SQL access MUST use parameterized queries. SQL MUST NOT be constructed through string formatting or concatenation.
2. File operations MUST prevent path traversal and symlink escapes. Canonical paths MUST be validated against an authorized root at the point of use; string-prefix checks are not authorization.
3. File operations MUST defend against race conditions and unsafe temporary files.
4. Writes MUST prevent unintended overwrite and partial-write corruption. Atomic replacement MUST be used where integrity requires it.
5. HTML, shell, SQL, log, and other output contexts MUST use context-appropriate encoding or parameterization. A generic sanitizer is not sufficient for every output context.

## 5. Dependency and build security

1. Dependency lockfile and build-tool reproducibility are governed by the Python Engineering Standard and Implementation Roadmap; this section owns security review of dependencies and artifacts.
2. Dependency changes MUST be reviewed for known vulnerabilities, transitive security impact, and license compatibility.
3. Release artifacts SHOULD include a software bill of materials (SBOM).
4. Critical dependencies MUST have a documented replacement or mitigation plan.
5. Artifact provenance and integrity SHOULD be verifiable for release artifacts.
6. Security findings MUST be triaged by exploitability, exposure, impact, and available remediation.
7. Every finding suppression MUST have an owner, rationale, compensating control, and review date. Findings MUST NOT be suppressed solely to obtain a green pipeline.

## 6. Security testing and evidence

1. Security tests MUST cover applicable authentication, authorization, trust-boundary, malformed-input, secret-leakage, serialization, path-traversal, and permission behaviors.
2. Tests MUST include synthetic secret-leakage and redaction cases.
3. Security test data MUST be synthetic and MUST NOT contain real credentials or production account identifiers.
4. Security acceptance evidence MUST identify the exact commit, test/scanner version, configuration, command, report, findings, and disposition.
5. A configured scanner or written security rule is not proof of execution or compliance. No security claim may be made without exact-commit evidence.
6. Security findings and accepted residual risks MUST be visible to reviewers; unresolved critical findings block acceptance.
