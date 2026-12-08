"""Machine-checkable Stage 0 debt and hand-off acceptance rules.

Structural validation is safe to run on every CI build. Phase eligibility is
stricter and additionally requires every mandatory check, independent review,
and explicit owner acceptance. Neither result replaces GitHub branch rules.
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, TypeGuard

_SHA = re.compile(r"^[0-9a-f]{40}$")
_FINDING_ID = re.compile(r"^[A-Z][A-Z0-9-]+$")
_REQUIRED = ("id", "status", "severity", "owner", "scope", "description")
ALLOWED_STATUSES = frozenset({"OPEN", "IN_PROGRESS", "BLOCKED", "CLOSED"})
REQUIRED_CHECKS = frozenset({"quality", "windows_mt5_wheel", "secret_scan"})


def _nonempty_text(value: Any) -> TypeGuard[str]:
    return isinstance(value, str) and bool(value.strip())


def _https_evidence_url(value: Any) -> TypeGuard[str]:
    return isinstance(value, str) and value.startswith("https://")


def validate_finding_registry(findings: Sequence[Any]) -> list[str]:
    """Validate one canonical finding list, including auditable closure evidence."""
    errors: list[str] = []
    if isinstance(findings, str | bytes) or not isinstance(findings, Sequence):
        return ["findings: must be a sequence"]
    if not findings:
        return ["findings: registry must not be empty"]

    seen: set[str] = set()
    for index, finding in enumerate(findings):
        prefix = f"findings[{index}]"
        if not isinstance(finding, Mapping):
            errors.append(f"{prefix}: finding must be an object")
            continue

        for field in _REQUIRED:
            if not _nonempty_text(finding.get(field)):
                errors.append(f"{prefix}: missing or invalid {field}")

        finding_id = finding.get("id")
        if _nonempty_text(finding_id):
            if not _FINDING_ID.fullmatch(finding_id):
                errors.append(f"{prefix}: invalid finding id")
            if finding_id in seen:
                errors.append(f"{prefix}: duplicate id {finding_id}")
            seen.add(finding_id)

        status = finding.get("status")
        if not isinstance(status, str) or status not in ALLOWED_STATUSES:
            allowed = ", ".join(sorted(ALLOWED_STATUSES))
            errors.append(f"{prefix}: invalid status; allowed: {allowed}")
            continue
        if status != "CLOSED":
            if "resolution" in finding:
                errors.append(
                    f"{prefix}: non-CLOSED finding must not carry active resolution evidence"
                )
            continue

        resolution = finding.get("resolution")
        if not isinstance(resolution, Mapping):
            errors.append(f"{prefix}: CLOSED requires resolution evidence")
            continue

        commit = resolution.get("commit")
        if not isinstance(commit, str) or not _SHA.fullmatch(commit):
            errors.append(f"{prefix}: invalid resolving commit SHA")

        tests = resolution.get("tests")
        if not isinstance(tests, list) or not tests:
            errors.append(f"{prefix}: CLOSED requires test execution evidence")
        else:
            for test_index, test in enumerate(tests):
                test_prefix = f"{prefix}: tests[{test_index}]"
                if not isinstance(test, Mapping):
                    errors.append(f"{test_prefix}: evidence must be an object")
                    continue
                if not _nonempty_text(test.get("command")):
                    errors.append(f"{test_prefix}: missing command")
                if test.get("subject_sha") != commit:
                    errors.append(f"{test_prefix}: test evidence must target the resolving commit")
                if not _https_evidence_url(test.get("evidence_url")):
                    errors.append(f"{test_prefix}: missing HTTPS evidence URL")
                if test.get("result") != "PASS" or test.get("executed") is not True:
                    errors.append(f"{test_prefix}: test must execute and PASS")
                collected = test.get("collected")
                if type(collected) is not int or collected < 1:
                    errors.append(f"{test_prefix}: collected test count must be positive")
                for counter in ("skipped", "xfailed", "xpassed", "flaky"):
                    if type(test.get(counter)) is not int or test[counter] != 0:
                        errors.append(f"{test_prefix}: {counter} must be zero")

        required_verification = finding.get("required_verification")
        if not isinstance(required_verification, str) or required_verification not in {
            "AUTOMATED_CI",
            "HUMAN_REVIEW",
        }:
            errors.append(f"{prefix}: required_verification must identify its evidence class")

        verification = resolution.get("independent_verification")
        if not isinstance(verification, Mapping):
            errors.append(f"{prefix}: CLOSED requires independent verification")
        else:
            verifier = verification.get("verifier")
            verified_commit = verification.get("commit")
            verification_type = verification.get("type")
            evidence_url = verification.get("evidence_url")
            if not _nonempty_text(verifier) or verifier == finding.get("owner"):
                errors.append(f"{prefix}: verifier must be independent of owner")
            if verification_type != required_verification:
                errors.append(f"{prefix}: verification type does not match required_verification")
            if not _https_evidence_url(evidence_url):
                errors.append(f"{prefix}: independent verification requires an HTTPS evidence URL")
            elif verification_type == "AUTOMATED_CI" and "/actions/runs/" not in evidence_url:
                errors.append(f"{prefix}: automated verification URL must identify an Actions run")
            elif verification_type == "HUMAN_REVIEW" and not any(
                marker in evidence_url for marker in ("/pull/", "/pulls/", "/reviews/")
            ):
                errors.append(f"{prefix}: human verification URL must identify a PR or review")
            if verified_commit != commit or verification.get("result") != "PASS":
                errors.append(f"{prefix}: independent verification must PASS same commit")
    return errors


def validate_status_document(document: Mapping[str, Any]) -> list[str]:
    """Validate the real status document and cross-check its duplicate registries."""
    errors: list[str] = []
    if not isinstance(document, Mapping):
        return ["status document: root must be an object"]

    active = document.get("active_findings")
    plan = document.get("remediation_plan")
    if not isinstance(active, list):
        errors.append("active_findings: must be a list")
        active = []
    if not isinstance(plan, Mapping):
        errors.append("remediation_plan: must be an object")
        plan = {}
    plan_findings = plan.get("findings")
    if not isinstance(plan_findings, list):
        errors.append("remediation_plan.findings: must be a list")
        plan_findings = []

    errors.extend(validate_finding_registry(active))
    if not plan_findings:
        errors.append("remediation_plan.findings: registry must not be empty")
    for index, item in enumerate(plan_findings):
        prefix = f"remediation_plan.findings[{index}]"
        if not isinstance(item, Mapping):
            errors.append(f"{prefix}: finding summary must be an object")
            continue
        if not _nonempty_text(item.get("id")):
            errors.append(f"{prefix}: missing or invalid id")
        if not isinstance(item.get("status"), str) or item.get("status") not in ALLOWED_STATUSES:
            allowed = ", ".join(sorted(ALLOWED_STATUSES))
            errors.append(f"{prefix}: invalid status; allowed: {allowed}")
        if not _nonempty_text(item.get("note")):
            errors.append(f"{prefix}: missing or invalid note")

    def index_registry(items: list[Any], label: str) -> dict[str, Mapping[str, Any]]:
        indexed: dict[str, Mapping[str, Any]] = {}
        for index, item in enumerate(items):
            if not isinstance(item, Mapping):
                continue
            item_id = item.get("id")
            if not _nonempty_text(item_id):
                continue
            if item_id in indexed:
                errors.append(f"{label}[{index}]: duplicate id {item_id}")
            else:
                indexed[item_id] = item
        return indexed

    active_by_id = index_registry(active, "active_findings")
    plan_by_id = index_registry(plan_findings, "remediation_plan.findings")
    if set(active_by_id) != set(plan_by_id):
        missing_plan = sorted(set(active_by_id) - set(plan_by_id))
        missing_active = sorted(set(plan_by_id) - set(active_by_id))
        if missing_plan:
            errors.append("remediation_plan.findings missing ids: " + ", ".join(missing_plan))
        if missing_active:
            errors.append("active_findings missing ids: " + ", ".join(missing_active))
    for finding_id in sorted(set(active_by_id) & set(plan_by_id)):
        if active_by_id[finding_id].get("status") != plan_by_id[finding_id].get("status"):
            errors.append(
                f"{finding_id}: status differs between active_findings and remediation_plan"
            )

    if plan.get("plan") != "docs/ENGINEERING_REMEDIATION_PLAN.md":
        errors.append("remediation_plan.plan must reference docs/ENGINEERING_REMEDIATION_PLAN.md")

    evidence = document.get("phase_acceptance_evidence")
    if not isinstance(evidence, Mapping):
        errors.append("phase_acceptance_evidence: must be an object")
    else:
        checks = evidence.get("required_checks")
        if not isinstance(checks, Mapping):
            errors.append("phase_acceptance_evidence.required_checks: must be an object")
        else:
            names = set(checks)
            if names != REQUIRED_CHECKS:
                errors.append(
                    "phase_acceptance_evidence.required_checks must contain exactly: "
                    + ", ".join(sorted(REQUIRED_CHECKS))
                )
            for name in sorted(REQUIRED_CHECKS & names):
                result = checks.get(name)
                if not isinstance(result, str) or result not in {"PASS", "FAIL", "NOT_RUN"}:
                    errors.append(
                        f"phase_acceptance_evidence.required_checks.{name}: invalid result"
                    )

    blockers = document.get("open_blockers")
    if not isinstance(blockers, list) or any(not _nonempty_text(item) for item in blockers):
        errors.append("open_blockers: must be a list of non-empty strings")

    gate = document.get("non_transferable_phase_debt_gate")
    if not isinstance(gate, Mapping) or gate.get("normative") is not True:
        errors.append("non_transferable_phase_debt_gate must remain normative")
    return errors


def evaluate_phase_acceptance(
    findings: Sequence[Mapping[str, Any]],
    required_checks: Mapping[str, str],
    *,
    independent_review: str,
    owner_acceptance: bool,
) -> tuple[str, list[str]]:
    """Return BLOCKED or ELIGIBLE; eligibility is not automatic phase approval."""
    errors = validate_finding_registry(findings)
    if errors:
        return "BLOCKED", errors

    open_findings = [str(item.get("id")) for item in findings if item.get("status") != "CLOSED"]
    if open_findings:
        errors.append("unresolved in-scope findings: " + ", ".join(open_findings))

    if not isinstance(required_checks, Mapping):
        errors.append("required check evidence must be an object")
    else:
        names = set(required_checks)
        missing = REQUIRED_CHECKS - names
        unexpected = names - REQUIRED_CHECKS
        if missing:
            errors.append("mandatory checks missing: " + ", ".join(sorted(missing)))
        if unexpected:
            errors.append("unexpected checks supplied: " + ", ".join(sorted(unexpected)))
        failed = sorted(
            name for name in REQUIRED_CHECKS & names if required_checks.get(name) != "PASS"
        )
        if failed:
            errors.append("mandatory checks not PASS: " + ", ".join(failed))

    if independent_review != "APPROVED":
        errors.append("independent review is not APPROVED")
    if owner_acceptance is not True:
        errors.append("explicit owner acceptance is missing")
    return ("BLOCKED", errors) if errors else ("ELIGIBLE", [])


def main() -> int:
    import argparse
    import json

    parser = argparse.ArgumentParser(description="Validate phase debt register.")
    parser.add_argument("--status", type=Path, default=Path("docs/IMPLEMENTATION_STATUS.json"))
    parser.add_argument(
        "--require-eligible",
        action="store_true",
        help="exit non-zero unless all findings are closed and all acceptance evidence is complete",
    )
    args = parser.parse_args()

    try:
        document = json.loads(args.status.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Unable to read status register: {exc}")
        return 2

    structural = validate_status_document(document)
    if structural:
        print("Status register validation: INVALID")
        for error in structural:
            print(f"- {error}")
        return 2

    evidence = document["phase_acceptance_evidence"]
    result, reasons = evaluate_phase_acceptance(
        document["active_findings"],
        evidence["required_checks"],
        independent_review=evidence.get("independent_review", "NOT_RECORDED"),
        owner_acceptance=evidence.get("owner_acceptance", False),
    )
    print(f"Phase acceptance: {result}")
    for reason in reasons:
        print(f"- {reason}")
    if args.require_eligible and result != "ELIGIBLE":
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
