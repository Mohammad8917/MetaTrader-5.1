"""Machine-checkable Stage 0 debt and hand-off acceptance rules.

This module evaluates governance evidence; it does not mark findings closed
based on prose status alone and does not replace GitHub review or CI.
"""
from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from typing import Any

_SHA = re.compile(r"^[0-9a-f]{40}$")
_REQUIRED = ("id", "status", "severity", "owner", "scope", "description")


def validate_finding_registry(findings: Sequence[Mapping[str, Any]]) -> list[str]:
    """Return structural/evidence defects; an empty list means well-formed only."""
    errors: list[str] = []
    seen: set[str] = set()
    for index, finding in enumerate(findings):
        prefix = f"findings[{index}]"
        for field in _REQUIRED:
            if not finding.get(field):
                errors.append(f"{prefix}: missing {field}")
        finding_id = finding.get("id")
        if isinstance(finding_id, str):
            if finding_id in seen:
                errors.append(f"{prefix}: duplicate id {finding_id}")
            seen.add(finding_id)
        if finding.get("status") not in {"OPEN", "IN_PROGRESS", "BLOCKED", "CLOSED"}:
            errors.append(f"{prefix}: invalid status")
        if finding.get("status") == "CLOSED":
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
                    if not test.get("command"):
                        errors.append(f"{test_prefix}: missing command")
                    if test.get("result") != "PASS" or test.get("executed") is not True:
                        errors.append(f"{test_prefix}: test must execute and PASS")
                    if not isinstance(test.get("collected"), int) or test["collected"] < 1:
                        errors.append(f"{test_prefix}: collected test count must be positive")
                    for counter in ("skipped", "xfailed", "xpassed", "flaky"):
                        if test.get(counter) != 0:
                            errors.append(f"{test_prefix}: {counter} must be zero")
            verification = resolution.get("independent_verification")
            if not isinstance(verification, Mapping):
                errors.append(f"{prefix}: CLOSED requires independent verification")
            else:
                verifier = verification.get("verifier")
                verified_commit = verification.get("commit")
                if not verifier or verifier == finding.get("owner"):
                    errors.append(f"{prefix}: verifier must be independent of owner")
                if verified_commit != commit or verification.get("result") != "PASS":
                    errors.append(f"{prefix}: independent verification must PASS same commit")
    return errors


def evaluate_phase_acceptance(
    findings: Sequence[Mapping[str, Any]],
    required_checks: Mapping[str, str],
    *,
    independent_review: str,
    owner_acceptance: bool,
) -> tuple[str, list[str]]:
    """Return BLOCKED or ELIGIBLE; ELIGIBLE is not automatic phase approval."""
    errors = validate_finding_registry(findings)
    if errors:
        return "BLOCKED", errors
    open_findings = [
        str(item.get("id")) for item in findings if item.get("status") != "CLOSED"
    ]
    if open_findings:
        errors.append("unresolved in-scope findings: " + ", ".join(open_findings))
    bad_checks = [
        name for name, result in required_checks.items() if result != "PASS"
    ]
    if bad_checks:
        errors.append("required checks not PASS: " + ", ".join(sorted(bad_checks)))
    if not required_checks:
        errors.append("required check evidence is empty")
    if independent_review != "APPROVED":
        errors.append("independent review is not APPROVED")
    if not owner_acceptance:
        errors.append("explicit owner acceptance is missing")
    return ("BLOCKED", errors) if errors else ("ELIGIBLE", [])


if __name__ == "__main__":
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description="Validate phase debt register.")
    parser.add_argument("--status", type=Path, default=Path("docs/IMPLEMENTATION_STATUS.json"))
    parser.add_argument("--require-eligible", action="store_true")
    args = parser.parse_args()
    document = json.loads(args.status.read_text(encoding="utf-8"))
    findings = document.get("active_findings", [])
    structural = validate_finding_registry(findings)
    if structural:
        raise SystemExit("\\n".join(structural))
    evidence = document.get("phase_acceptance_evidence", {})
    result, reasons = evaluate_phase_acceptance(
        findings,
        evidence.get("required_checks", {}),
        independent_review=evidence.get("independent_review", "NOT_RECORDED"),
        owner_acceptance=evidence.get("owner_acceptance", False),
    )
    print(f"Phase acceptance: {result}")
    for reason in reasons:
        print(f"- {reason}")
    if args.require_eligible and result != "ELIGIBLE":
        raise SystemExit(1)
