# Secret Scan Allowlist

**Policy:** No detector rule is globally disabled. Every exception must be tied to one immutable Gitleaks fingerprint and reviewed evidence.

## FPR-001 — synthetic UUID used by a schema test

- **Exact fingerprint:** `24d487409efd1f4cfd52610f693973c44d61964c:tests/test_bridge_schema.py:generic-api-key:152`
- **Detector:** `generic-api-key`
- **Historical location:** commit `24d487409efd1f4cfd52610f693973c44d61964c`, test fixture for `idempotency_key`
- **Disposition:** false positive; the value is a deterministic synthetic UUID used only to test UUID validation. It is not an authentication credential, API token, account secret, or live key.
- **Scope:** the exact commit/path/rule/line fingerprint only, recorded in the root `.gitleaksignore`. No broad rule suppression is permitted.
- **Current source:** the fixture is assembled from UUID segments so the scanner does not confuse the synthetic test value with a credential.
- **Revalidation:** if the historical line or fingerprint changes, re-evaluate the finding and update this record; do not expand the allowlist without evidence.

The full-history scan remains enabled. This exception does not authorize ignoring any other finding, including another value matching the same detector rule.
