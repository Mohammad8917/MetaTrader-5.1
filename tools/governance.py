"""Machine-checkable Stage 0 debt and hand-off acceptance rules.

Structural validation is safe to run on every CI build. Phase eligibility is
stricter and additionally requires every mandatory check, independent review,
and explicit owner acceptance. Neither result replaces GitHub branch rules.
"""

from __future__ import annotations

import re
import subprocess
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, TypeGuard
from urllib.parse import urlsplit

_SHA = re.compile(r"^[0-9a-f]{40}$")
_FINDING_ID = re.compile(r"^[A-Z][A-Z0-9-]+$")
_REQUIRED = ("id", "status", "severity", "owner", "scope", "description")
ALLOWED_STATUSES = frozenset({"OPEN", "IN_PROGRESS", "BLOCKED", "CLOSED"})
REQUIRED_CHECKS = frozenset({"quality", "windows_mt5_wheel", "secret_scan"})
_REPOSITORY_URL = "https://github.com/Mohammad8917/MetaTrader-5.1"
_ACTIONS_RUN_PATH = r"/Mohammad8917/MetaTrader-5\.1/actions/runs/[1-9][0-9]*"
_PULL_REQUEST_PATH = r"/Mohammad8917/MetaTrader-5\.1/pulls?/[1-9][0-9]*"


def _nonempty_text(value: Any) -> TypeGuard[str]:
    return isinstance(value, str) and bool(value.strip())


def _github_evidence_url(value: Any, path_pattern: str) -> TypeGuard[str]:
    """Accept HTTPS GitHub evidence URLs whose path matches a narrow resource pattern."""
    if not isinstance(value, str):
        return False
    try:
        parsed = urlsplit(value)
        return (
            parsed.scheme == "https"
            and parsed.netloc == "github.com"
            and parsed.username is None
            and parsed.password is None
            and parsed.port is None
            and re.fullmatch(path_pattern, parsed.path) is not None
            and not parsed.query
        )
    except ValueError:
        return False


def _valid_sha(value: Any) -> TypeGuard[str]:
    return isinstance(value, str) and _SHA.fullmatch(value) is not None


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
                if not _github_evidence_url(test.get("evidence_url"), _ACTIONS_RUN_PATH):
                    errors.append(f"{test_prefix}: evidence URL must identify a GitHub Actions run")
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
            elif verification_type == "AUTOMATED_CI" and not _github_evidence_url(
                evidence_url, r"/[^/]+/[^/]+/actions/runs/[1-9][0-9]*"
            ):
                errors.append(
                    f"{prefix}: automated verification URL must identify a GitHub Actions run"
                )
            elif verification_type == "HUMAN_REVIEW" and not _github_evidence_url(
                evidence_url, _PULL_REQUEST_PATH
            ):
                errors.append(f"{prefix}: human verification URL must identify a GitHub PR")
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
            check_shas: set[str] = set()
            check_run_ids: set[int] = set()
            for name in sorted(REQUIRED_CHECKS & names):
                item = checks.get(name)
                prefix = f"phase_acceptance_evidence.required_checks.{name}"
                if not isinstance(item, Mapping):
                    errors.append(f"{prefix}: must be an evidence object")
                    continue
                check_status = item.get("status")
                if not isinstance(check_status, str) or check_status not in {
                    "PASS",
                    "FAIL",
                    "NOT_RUN",
                }:
                    errors.append(f"{prefix}.status: invalid result")
                subject_sha = item.get("subject_sha")
                if not _valid_sha(subject_sha):
                    errors.append(f"{prefix}.subject_sha: invalid commit SHA")
                else:
                    check_shas.add(subject_sha)
                if type(item.get("run_id")) is not int or item["run_id"] < 1:
                    errors.append(f"{prefix}.run_id: must be a positive integer")
                run_id = item.get("run_id")
                if type(run_id) is int and run_id > 0:
                    check_run_ids.add(run_id)
                expected_url = (
                    f"{_REPOSITORY_URL}/actions/runs/{run_id}"
                    if type(run_id) is int and run_id > 0
                    else ""
                )
                if item.get("run_url") != expected_url:
                    errors.append(
                        f"{prefix}.run_url: must identify the matching repository Actions run"
                    )
            if len(check_shas) > 1:
                errors.append("phase acceptance check evidence must target one common commit SHA")
            if len(check_run_ids) > 1:
                errors.append(
                    "phase acceptance check evidence must identify one common Actions run"
                )

            # Once checks establish a candidate, every external acceptance record
            # must refer to that same candidate. Shape-valid but stale evidence blocks.
            if len(check_shas) == 1:
                candidate_sha = next(iter(check_shas))
                review_record = evidence.get("independent_review")
                if isinstance(review_record, Mapping) and review_record.get("state") == "APPROVED":
                    if review_record.get("reviewed_sha") != candidate_sha:
                        errors.append(
                            "phase acceptance independent review must target the "
                            "checks' candidate SHA"
                        )
                owner_record = evidence.get("owner_acceptance")
                if isinstance(owner_record, Mapping) and owner_record.get("accepted") is True:
                    if owner_record.get("accepted_sha") != candidate_sha:
                        errors.append(
                            "phase acceptance owner acceptance must target the "
                            "checks' candidate SHA"
                        )

        review = evidence.get("independent_review")
        if not isinstance(review, Mapping):
            errors.append(
                "phase_acceptance_evidence.independent_review: must be an evidence object"
            )
        elif not isinstance(review.get("state"), str) or review.get("state") not in {
            "APPROVED",
            "NOT_RECORDED",
        }:
            errors.append("phase_acceptance_evidence.independent_review.state: invalid state")
        elif review.get("state") == "APPROVED":
            if not _nonempty_text(review.get("reviewer_login")) or review.get(
                "reviewer_login"
            ) == review.get("author_login"):
                errors.append(
                    "phase_acceptance_evidence.independent_review: reviewer must differ from author"
                )
            if not _valid_sha(review.get("reviewed_sha")):
                errors.append(
                    "phase_acceptance_evidence.independent_review.reviewed_sha: invalid SHA"
                )
            review_id = review.get("review_id")
            if type(review_id) is not int or review_id < 1:
                errors.append("phase_acceptance_evidence.independent_review.review_id: invalid ID")
            expected_url = (
                f"{_REPOSITORY_URL}/pull/3#pullrequestreview-{review_id}"
                if type(review_id) is int and review_id > 0
                else ""
            )
            if review.get("evidence_url") != expected_url:
                errors.append(
                    "phase_acceptance_evidence.independent_review.evidence_url: "
                    "invalid PR review URL"
                )

        owner = evidence.get("owner_acceptance")
        if not isinstance(owner, Mapping):
            errors.append("phase_acceptance_evidence.owner_acceptance: must be an evidence object")
        elif type(owner.get("accepted")) is not bool:
            errors.append("phase_acceptance_evidence.owner_acceptance.accepted: must be boolean")
        elif owner.get("accepted") is True:
            if not _nonempty_text(owner.get("owner_login")) or owner.get(
                "owner_login"
            ) != owner.get("repository_owner"):
                errors.append(
                    "phase_acceptance_evidence.owner_acceptance: "
                    "acceptance must come from repository owner"
                )
            if not _valid_sha(owner.get("accepted_sha")):
                errors.append(
                    "phase_acceptance_evidence.owner_acceptance.accepted_sha: invalid SHA"
                )
            comment_id = owner.get("comment_id")
            if type(comment_id) is not int or comment_id < 1:
                errors.append("phase_acceptance_evidence.owner_acceptance.comment_id: invalid ID")
            expected_url = (
                f"{_REPOSITORY_URL}/pull/3#issuecomment-{comment_id}"
                if type(comment_id) is int and comment_id > 0
                else ""
            )
            if owner.get("evidence_url") != expected_url:
                errors.append(
                    "phase_acceptance_evidence.owner_acceptance.evidence_url: "
                    "invalid PR comment URL"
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
    required_checks: Mapping[str, Any],
    *,
    candidate_sha: str,
    independent_review: Mapping[str, Any],
    owner_acceptance: Mapping[str, Any],
) -> tuple[str, list[str]]:
    """Evaluate structured, candidate-bound evidence; this does not authenticate GitHub records."""
    errors = validate_finding_registry(findings)
    if errors:
        return "BLOCKED", errors

    if not _valid_sha(candidate_sha):
        errors.append("candidate SHA is missing or invalid")

    open_findings = [str(item.get("id")) for item in findings if item.get("status") != "CLOSED"]
    if open_findings:
        errors.append("unresolved in-scope findings: " + ", ".join(open_findings))

    check_run_ids: set[int] = set()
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
        for name in sorted(REQUIRED_CHECKS & names):
            item = required_checks.get(name)
            if not isinstance(item, Mapping):
                errors.append(f"{name}: structured GitHub Actions evidence is required")
                continue
            if item.get("status") != "PASS":
                errors.append(f"{name}: mandatory check is not PASS")
            if item.get("subject_sha") != candidate_sha:
                errors.append(f"{name}: check evidence does not target the candidate SHA")
            run_id = item.get("run_id")
            expected_url = (
                f"https://github.com/Mohammad8917/MetaTrader-5.1/actions/runs/{run_id}"
                if type(run_id) is int and run_id > 0
                else ""
            )
            if type(run_id) is not int or run_id < 1:
                errors.append(f"{name}: Actions run ID must be a positive integer")
            if item.get("run_url") != expected_url:
                errors.append(f"{name}: Actions URL does not identify the recorded run")
            if type(run_id) is int and run_id > 0:
                check_run_ids.add(run_id)

        if len(check_run_ids) > 1:
            errors.append("mandatory checks must come from one common GitHub Actions run")

    if not isinstance(independent_review, Mapping) or independent_review.get("state") != "APPROVED":
        errors.append("independent GitHub PR approval is not recorded")
    else:
        reviewer_login = independent_review.get("reviewer_login")
        author_login = independent_review.get("author_login")
        if not _nonempty_text(reviewer_login) or not _nonempty_text(author_login):
            errors.append("independent review must identify reviewer and PR author")
        elif reviewer_login == author_login:
            errors.append("independent reviewer must differ from PR author")
        if independent_review.get("reviewed_sha") != candidate_sha:
            errors.append("independent review does not target the exact candidate SHA")
        review_id = independent_review.get("review_id")
        expected_url = (
            f"https://github.com/Mohammad8917/MetaTrader-5.1/pull/3#pullrequestreview-{review_id}"
            if type(review_id) is int and review_id > 0
            else ""
        )
        if independent_review.get("evidence_url") != expected_url:
            errors.append("independent review URL does not identify the recorded GitHub review")

    if not isinstance(owner_acceptance, Mapping) or owner_acceptance.get("accepted") is not True:
        errors.append("explicit owner acceptance is missing")
    else:
        owner_login = owner_acceptance.get("owner_login")
        repository_owner = owner_acceptance.get("repository_owner")
        if not _nonempty_text(owner_login) or not _nonempty_text(repository_owner):
            errors.append("owner acceptance must identify its author and repository owner")
        elif owner_login != repository_owner:
            errors.append("owner acceptance must be authored by the repository owner")
        if owner_acceptance.get("accepted_sha") != candidate_sha:
            errors.append("owner acceptance does not target the exact candidate SHA")
        comment_id = owner_acceptance.get("comment_id")
        expected_url = (
            f"https://github.com/Mohammad8917/MetaTrader-5.1/pull/3#issuecomment-{comment_id}"
            if type(comment_id) is int and comment_id > 0
            else ""
        )
        if owner_acceptance.get("evidence_url") != expected_url:
            errors.append("owner acceptance URL does not identify the recorded GitHub comment")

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
    try:
        candidate_sha = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"Unable to determine candidate SHA: {exc}")
        return 2

    result, reasons = evaluate_phase_acceptance(
        document["active_findings"],
        evidence["required_checks"],
        candidate_sha=candidate_sha,
        independent_review=evidence.get("independent_review", {}),
        owner_acceptance=evidence.get("owner_acceptance", {}),
    )
    print(f"Phase acceptance: {result}")
    for reason in reasons:
        print(f"- {reason}")
    if args.require_eligible and result != "ELIGIBLE":
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
