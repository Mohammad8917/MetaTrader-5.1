"""Executable checks for the Stage 0 engineering baseline."""

from __future__ import annotations

import json
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest
from contracts.drawing_port import DrawingObjectSpec
from tools.check_architecture import (
    check_python_architecture,
    dynamic_imports,
    find_cycles,
    forbidden_external_imports,
    resolve_mql5_include,
    resolve_python_imports,
)

ROOT = Path(__file__).resolve().parents[1]


def test_project_targets_exact_python_patch() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert project["project"]["requires-python"] == "==3.13.17"
    assert (ROOT / ".python-version").read_text(encoding="utf-8").strip() == "3.13.17"
    assert project["project"]["version"] == "0.1.0"


def test_status_register_is_structurally_valid_and_blocks_production_batches() -> None:
    from tools.governance import validate_status_document

    status = json.loads((ROOT / "docs/IMPLEMENTATION_STATUS.json").read_text(encoding="utf-8"))
    assert status["stage"] == "STAGE_0_ENGINEERING_FOUNDATION"
    assert status["accepted_batches"] == []
    assert status["active_production_batch"] is None
    assert status["production_implementation_started"] is False
    assert validate_status_document(status) == []


def test_bridge_contract_distinguishes_all_identifiers() -> None:
    text = (ROOT / "docs/BRIDGE_PROTOCOL.md").read_text(encoding="utf-8")
    for field in (
        "message_id",
        "request_id",
        "correlation_id",
        "session_id",
        "batch_id",
        "sequence",
        "protocol_version",
        "schema_version",
    ):
        assert field in text
    assert "transport ADR" in text
    assert "No exactly-once claim" in text


def test_environment_template_has_no_live_credentials() -> None:
    text = (ROOT / ".env.example").read_text(encoding="utf-8")
    forbidden_values = ("your_token", "your_password", "123456", "ghp_")
    assert not any(value in text.lower() for value in forbidden_values)
    assert "TELEGRAM_BOT_TOKEN=" in text
    assert "MT5_PASSWORD=" in text
    ignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
    assert ".env" in ignore
    assert "!.env.example" in ignore


def test_manifest_and_repository_inventory_validator() -> None:
    result = subprocess.run(
        [sys.executable, "tools/validate_manifest.py"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_architecture_import_boundary_checker() -> None:
    result = subprocess.run(
        [sys.executable, "tools/check_architecture.py"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_stage0_support_files_are_present() -> None:
    required = (
        ".python-version",
        "pyproject.toml",
        ".gitignore",
        ".env.example",
        ".gitleaksignore",
        ".github/workflows/ci.yml",
        "docs/BRIDGE_PROTOCOL.md",
        "schemas/bridge/envelope.schema.json",
        "schemas/bridge/command_payload.schema.json",
        "tests/test_bridge_schema.py",
        "docs/TEST_STRATEGY.md",
        "docs/SECURITY_SCAN_ALLOWLIST.md",
        "docs/BRANCH_PROTECTION_POLICY.md",
        "docs/LEGACY_INVENTORY.md",
        "docs/IMPLEMENTATION_STATUS.json",
        "docs/ENGINEERING_REMEDIATION_PLAN.md",
        "contracts/__init__.py",
        "contracts/drawing_port.py",
        "tools/__init__.py",
        "tools/check_architecture.py",
        "tools/governance.py",
        "tools/validate_manifest.py",
    )
    for relative in required:
        assert (ROOT / relative).is_file(), relative


def test_all_tracked_production_files_have_required_metadata() -> None:
    result = subprocess.run(
        ["git", "ls-files"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    production_roots = {
        "core",
        "mt5",
        "mql5",
        "analysis",
        "signals",
        "chart",
        "telegram",
        "storage",
        "monitoring",
        "backtesting",
        "scripts",
    }
    source_suffixes = {".py", ".mq5", ".mqh", ".sql"}
    tracked = [
        ROOT / item
        for item in result.stdout.splitlines()
        if Path(item).parts
        and Path(item).parts[0] in production_roots
        and Path(item).suffix in source_suffixes
    ]
    status = json.loads((ROOT / "docs/IMPLEMENTATION_STATUS.json").read_text(encoding="utf-8"))
    if not tracked:
        assert status["accepted_batches"] == []
        return

    required_fields = (
        "Project: MetaTrader-5.1",
        "Module:",
        "Module-Version:",
        "Author: hasanzadeh",
        "Responsibility:",
        "Public API:",
        "Allowed Dependencies:",
        "Forbidden Dependencies:",
        "Inputs and Outputs:",
        "Side Effects:",
        "Failure Semantics:",
        "Tests:",
    )
    for path in tracked:
        header = chr(10).join(path.read_text(encoding="utf-8").splitlines()[:80])
        for field in required_fields:
            assert field in header, f"{path} missing header field {field}"
        if path.suffix == ".py":
            assert "Python: 3.13.17" in header, f"{path} missing Python target"


def test_analysis_rejects_forbidden_external_imports() -> None:
    import ast

    source = ast.parse(
        "import socket\n"
        "from requests import get\n"
        "import importlib\n"
        "importlib.import_module('sqlite3')"
    )
    dynamic_targets, errors = dynamic_imports(ROOT / "analysis" / "sample.py", source)
    assert errors == []
    assert forbidden_external_imports("analysis", source, dynamic_targets) == [
        "requests",
        "socket",
        "sqlite3",
    ]


def test_architecture_checker_enforces_external_dependency_boundaries(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import tools.check_architecture as checker

    files: list[Path] = []
    for owner, imported in (
        ("core", "sqlite3"),
        ("analysis", "http.client"),
        ("signals", "requests"),
        ("chart", "MetaTrader5"),
    ):
        module_dir = tmp_path / owner
        module_dir.mkdir()
        source = module_dir / "sample.py"
        source.write_text(f"import {imported}\n", encoding="utf-8")
        files.append(source)

    monkeypatch.setattr(checker, "ROOT", tmp_path)
    failures = check_python_architecture(files)
    assert any("core" in item and "sqlite3" in item for item in failures)
    assert any("analysis" in item and "http" in item for item in failures)
    assert any("chart" in item and "MetaTrader5" in item for item in failures)
    assert any("signals" in item and "requests" in item for item in failures)


def test_chart_and_signals_reject_direct_mt5_sdk_imports() -> None:
    import ast

    source = ast.parse("import MetaTrader5")
    assert forbidden_external_imports("chart", source, set()) == ["MetaTrader5"]
    assert forbidden_external_imports("signals", source, set()) == ["MetaTrader5"]


def test_unrestricted_modules_are_not_subject_to_module_specific_external_denylist() -> None:
    import ast

    source = ast.parse("import socket")
    assert forbidden_external_imports("scripts", source, set()) == []


def test_architecture_cycle_detector_rejects_cycles() -> None:
    graph = {
        "analysis.structure": {"analysis.swings"},
        "analysis.swings": {"analysis.structure"},
    }
    assert find_cycles(graph) == [["analysis.structure", "analysis.swings", "analysis.structure"]]


def test_architecture_cycle_detector_accepts_acyclic_graph() -> None:
    graph = {
        "core.contracts": set(),
        "mt5.connection": {"core.contracts"},
        "analysis.structure": {"core.contracts"},
    }
    assert find_cycles(graph) == []


def test_architecture_resolves_relative_imports() -> None:
    import ast

    source = ROOT / "analysis" / "sample.py"
    tree = ast.parse("from .swings import pivots")
    modules = {
        "analysis.sample",
        "analysis.swings",
        "analysis.swings.pivots",
    }
    targets, errors = resolve_python_imports(source, tree, modules)
    assert targets == {"analysis.swings.pivots"}
    assert errors == []


def test_readme_lists_stage0_support_files_without_duplicate_test_path() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    tree = readme.split("```text", 1)[1].split("```", 1)[0]
    assert "IMPLEMENTATION_STATUS.json" in tree
    assert tree.count("test_stage0_governance.py") == 1
    assert "test_bridge_schema.py" in tree


def test_mql5_include_resolver_rejects_paths_outside_repository() -> None:
    source = ROOT / "mql5" / "Experts" / "sample.mq5"
    assert resolve_mql5_include(source, "../../../../../../outside.mqh") is None


def test_secret_scan_allowlist_is_exact_and_documented() -> None:
    expected = (
        "24d487409efd1f4cfd52610f693973c44d61964c:tests/test_bridge_schema.py:generic-api-key:152"
    )
    entries = [
        line.strip()
        for line in (ROOT / ".gitleaksignore").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    assert entries == [expected]
    policy = (ROOT / "docs/SECURITY_SCAN_ALLOWLIST.md").read_text(encoding="utf-8")
    assert expected in policy
    assert "No detector rule is globally disabled" in policy


def _finding(status: str = "OPEN") -> dict[str, object]:
    item: dict[str, object] = {
        "id": "TEST-001",
        "status": status,
        "severity": "HIGH",
        "owner": "producer",
        "scope": "current-batch",
        "description": "synthetic finding for governance tests",
        "required_verification": "HUMAN_REVIEW",
    }
    if status == "CLOSED":
        item["resolution"] = {
            "commit": "a" * 40,
            "tests": [
                {
                    "command": "pytest tests/test_stage0_governance.py",
                    "subject_sha": "a" * 40,
                    "evidence_url": "https://github.com/Mohammad8917/MetaTrader-5.1/actions/runs/1",
                    "result": "PASS",
                    "executed": True,
                    "collected": 8,
                    "skipped": 0,
                    "xfailed": 0,
                    "xpassed": 0,
                    "flaky": 0,
                }
            ],
            "independent_verification": {
                "verifier": "independent-reviewer",
                "type": "HUMAN_REVIEW",
                "commit": "a" * 40,
                "evidence_url": "https://github.com/Mohammad8917/MetaTrader-5.1/pull/1",
                "result": "PASS",
            },
        }
    return item


def _phase_checks(candidate_sha: str = "a" * 40) -> dict[str, dict[str, object]]:
    run_url = "https://github.com/Mohammad8917/MetaTrader-5.1/actions/runs/1"
    return {
        name: {"status": "PASS", "subject_sha": candidate_sha, "run_id": 1, "run_url": run_url}
        for name in ("quality", "windows_mt5_wheel", "secret_scan")
    }


def _phase_review(candidate_sha: str = "a" * 40) -> dict[str, object]:
    return {
        "state": "APPROVED",
        "reviewer_login": "independent-reviewer",
        "author_login": "project-owner",
        "reviewed_sha": candidate_sha,
        "review_id": 7,
        "evidence_url": "https://github.com/Mohammad8917/MetaTrader-5.1/pull/3#pullrequestreview-7",
    }


def _phase_owner_acceptance(candidate_sha: str = "a" * 40) -> dict[str, object]:
    return {
        "accepted": True,
        "owner_login": "project-owner",
        "repository_owner": "project-owner",
        "accepted_sha": candidate_sha,
        "comment_id": 8,
        "evidence_url": "https://github.com/Mohammad8917/MetaTrader-5.1/pull/3#issuecomment-8",
    }


def test_zero_carryover_blocks_open_finding() -> None:
    from tools.governance import evaluate_phase_acceptance

    state, reasons = evaluate_phase_acceptance(
        [_finding()],
        _phase_checks(),
        candidate_sha="a" * 40,
        independent_review=_phase_review(),
        owner_acceptance=_phase_owner_acceptance(),
    )
    assert state == "BLOCKED"
    assert any("TEST-001" in reason for reason in reasons)


def test_zero_carryover_rejects_missing_owner_and_scope() -> None:
    from tools.governance import validate_finding_registry

    finding = _finding()
    finding["owner"] = ""
    finding["scope"] = ""
    errors = validate_finding_registry([finding])
    assert any("missing or invalid owner" in error for error in errors)
    assert any("missing or invalid scope" in error for error in errors)


def test_zero_carryover_rejects_empty_and_noncanonical_registries() -> None:
    from tools.governance import validate_finding_registry

    assert any("must not be empty" in error for error in validate_finding_registry([]))
    errors = validate_finding_registry([_finding("RESOLVED")])
    assert any("invalid status" in error for error in errors)


def test_zero_carryover_rejects_malformed_status_types_without_crashing() -> None:
    from tools.governance import validate_finding_registry, validate_status_document

    finding = _finding()
    finding["status"] = ["OPEN"]
    assert any("invalid status" in error for error in validate_finding_registry([finding]))

    status = json.loads((ROOT / "docs/IMPLEMENTATION_STATUS.json").read_text(encoding="utf-8"))
    status["remediation_plan"]["findings"][0]["status"] = ["CLOSED"]
    errors = validate_status_document(status)
    assert any("invalid status" in error for error in errors)

    status = json.loads((ROOT / "docs/IMPLEMENTATION_STATUS.json").read_text(encoding="utf-8"))
    status["phase_acceptance_evidence"]["required_checks"]["quality"] = ["PASS"]
    errors = validate_status_document(status)
    assert any("quality: must be an evidence object" in error for error in errors)


def test_zero_carryover_rejects_closed_without_resolution_commit() -> None:
    from tools.governance import validate_finding_registry

    finding = _finding("CLOSED")
    finding["resolution"] = {"commit": "not-a-sha", "tests": ["pytest"]}
    errors = validate_finding_registry([finding])
    assert any("invalid resolving commit SHA" in error for error in errors)
    assert any("independent verification" in error for error in errors)


def test_zero_carryover_binds_closure_evidence_to_commit_and_source() -> None:
    from tools.governance import validate_finding_registry

    finding = _finding("CLOSED")
    resolution = finding["resolution"]
    assert isinstance(resolution, dict)
    tests = resolution["tests"]
    assert isinstance(tests, list)
    tests[0]["subject_sha"] = "b" * 40
    errors = validate_finding_registry([finding])
    assert any("test evidence must target the resolving commit" in error for error in errors)

    tests[0]["subject_sha"] = "a" * 40
    tests[0]["evidence_url"] = "file:///tmp/test.log"
    errors = validate_finding_registry([finding])
    assert any("evidence URL must identify a GitHub Actions run" in error for error in errors)

    tests[0]["evidence_url"] = "https://github.com/Mohammad8917/MetaTrader-5.1/actions/runs/1"
    verification = resolution["independent_verification"]
    assert isinstance(verification, dict)
    verification["type"] = "AUTOMATED_CI"
    errors = validate_finding_registry([finding])
    assert any("verification type does not match" in error for error in errors)

    finding["required_verification"] = "AUTOMATED_CI"
    verification["evidence_url"] = "https://github.com/Mohammad8917/MetaTrader-5.1/pull/1"
    errors = validate_finding_registry([finding])
    assert any("automated verification URL" in error for error in errors)


def test_zero_carryover_rejects_owner_as_independent_verifier() -> None:
    from tools.governance import validate_finding_registry

    finding = _finding("CLOSED")
    resolution = finding["resolution"]
    assert isinstance(resolution, dict)
    verification = resolution["independent_verification"]
    assert isinstance(verification, dict)
    verification["verifier"] = "producer"
    assert any("independent of owner" in error for error in validate_finding_registry([finding]))


def test_zero_carryover_rejects_skipped_or_vacuous_test_evidence() -> None:
    from tools.governance import validate_finding_registry

    finding = _finding("CLOSED")
    resolution = finding["resolution"]
    assert isinstance(resolution, dict)
    test_evidence = resolution["tests"]
    assert isinstance(test_evidence, list)
    test_evidence[0]["skipped"] = 1
    test_evidence[0]["collected"] = 0
    errors = validate_finding_registry([finding])
    assert any("skipped must be zero" in error for error in errors)
    assert any("collected test count must be positive" in error for error in errors)


def test_zero_carryover_rejects_duplicate_finding_ids() -> None:
    from tools.governance import validate_finding_registry

    errors = validate_finding_registry([_finding(), _finding()])
    assert any("duplicate id TEST-001" in error for error in errors)


def test_zero_carryover_requires_exact_mandatory_checks() -> None:
    from tools.governance import evaluate_phase_acceptance

    state, reasons = evaluate_phase_acceptance(
        [_finding("CLOSED")],
        {"quality": _phase_checks()["quality"], "security": _phase_checks()["quality"]},
        candidate_sha="a" * 40,
        independent_review=_phase_review(),
        owner_acceptance=_phase_owner_acceptance(),
    )
    assert state == "BLOCKED"
    assert any("mandatory checks missing" in reason for reason in reasons)
    assert any("unexpected checks supplied" in reason for reason in reasons)

    state, reasons = evaluate_phase_acceptance(
        [_finding("CLOSED")],
        {},
        candidate_sha="a" * 40,
        independent_review=_phase_review(),
        owner_acceptance=_phase_owner_acceptance(),
    )
    assert state == "BLOCKED"
    assert any("mandatory checks missing" in reason for reason in reasons)


def test_zero_carryover_rejects_failed_mandatory_check() -> None:
    from tools.governance import evaluate_phase_acceptance

    checks = _phase_checks()
    checks["secret_scan"]["status"] = "FAIL"
    state, reasons = evaluate_phase_acceptance(
        [_finding("CLOSED")],
        checks,
        candidate_sha="a" * 40,
        independent_review=_phase_review(),
        owner_acceptance=_phase_owner_acceptance(),
    )
    assert state == "BLOCKED"
    assert any("secret_scan" in reason for reason in reasons)


def test_zero_carryover_requires_independent_review_and_owner_acceptance() -> None:
    from tools.governance import evaluate_phase_acceptance

    state, reasons = evaluate_phase_acceptance(
        [_finding("CLOSED")],
        _phase_checks(),
        candidate_sha="a" * 40,
        independent_review={"state": "NOT_RECORDED"},
        owner_acceptance={"accepted": False},
    )
    assert state == "BLOCKED"
    assert any("independent GitHub PR approval" in reason for reason in reasons)
    assert any("owner acceptance" in reason for reason in reasons)


def test_zero_carryover_allows_eligible_only_with_complete_evidence() -> None:
    from tools.governance import evaluate_phase_acceptance

    state, reasons = evaluate_phase_acceptance(
        [_finding("CLOSED")],
        _phase_checks(),
        candidate_sha="a" * 40,
        independent_review=_phase_review(),
        owner_acceptance=_phase_owner_acceptance(),
    )
    assert state == "ELIGIBLE"
    assert reasons == []


def test_phase_acceptance_rejects_stale_or_unstructured_github_evidence() -> None:
    from tools.governance import evaluate_phase_acceptance

    checks = _phase_checks()
    checks["quality"]["subject_sha"] = "b" * 40
    state, reasons = evaluate_phase_acceptance(
        [_finding("CLOSED")],
        checks,
        candidate_sha="a" * 40,
        independent_review=_phase_review(),
        owner_acceptance=_phase_owner_acceptance(),
    )
    assert state == "BLOCKED"
    assert any("quality: check evidence does not target" in reason for reason in reasons)

    state, reasons = evaluate_phase_acceptance(
        [_finding("CLOSED")],
        {"quality": "PASS", "windows_mt5_wheel": "PASS", "secret_scan": "PASS"},
        candidate_sha="a" * 40,
        independent_review=_phase_review(),
        owner_acceptance=_phase_owner_acceptance(),
    )
    assert state == "BLOCKED"
    assert any("structured GitHub Actions evidence" in reason for reason in reasons)


def test_phase_acceptance_rejects_author_review_and_wrong_owner_identity() -> None:
    from tools.governance import evaluate_phase_acceptance

    review = _phase_review()
    review["reviewer_login"] = review["author_login"]
    owner = _phase_owner_acceptance()
    owner["owner_login"] = "unrelated-user"
    state, reasons = evaluate_phase_acceptance(
        [_finding("CLOSED")],
        _phase_checks(),
        candidate_sha="a" * 40,
        independent_review=review,
        owner_acceptance=owner,
    )
    assert state == "BLOCKED"
    assert any("reviewer must differ" in reason for reason in reasons)
    assert any("repository owner" in reason for reason in reasons)


def test_phase_acceptance_rejects_missing_review_owner_and_run_identifiers() -> None:
    from tools.governance import evaluate_phase_acceptance

    checks = _phase_checks()
    checks["quality"]["run_id"] = 0
    review = _phase_review()
    review["reviewer_login"] = ""
    owner = _phase_owner_acceptance()
    owner["owner_login"] = ""
    state, reasons = evaluate_phase_acceptance(
        [_finding("CLOSED")],
        checks,
        candidate_sha="a" * 40,
        independent_review=review,
        owner_acceptance=owner,
    )
    assert state == "BLOCKED"
    assert any("Actions run ID must be a positive integer" in reason for reason in reasons)
    assert any("identify reviewer and PR author" in reason for reason in reasons)
    assert any("identify its author and repository owner" in reason for reason in reasons)


def test_status_register_rejects_phase_checks_from_different_runs_or_commits() -> None:
    from tools.governance import validate_status_document

    status = json.loads((ROOT / "docs/IMPLEMENTATION_STATUS.json").read_text(encoding="utf-8"))
    status["phase_acceptance_evidence"]["required_checks"]["quality"]["subject_sha"] = "a" * 40
    errors = validate_status_document(status)
    assert any("one common commit SHA" in error for error in errors)

    status = json.loads((ROOT / "docs/IMPLEMENTATION_STATUS.json").read_text(encoding="utf-8"))
    status["phase_acceptance_evidence"]["required_checks"]["quality"]["run_id"] += 1
    errors = validate_status_document(status)
    assert any("one common Actions run" in error for error in errors)


def test_status_register_binds_review_and_owner_acceptance_to_check_candidate() -> None:
    from tools.governance import validate_status_document

    status = json.loads((ROOT / "docs/IMPLEMENTATION_STATUS.json").read_text(encoding="utf-8"))
    evidence = status["phase_acceptance_evidence"]
    candidate_sha = "a" * 40
    for item in evidence["required_checks"].values():
        item["subject_sha"] = candidate_sha
        item["status"] = "PASS"
    evidence["independent_review"] = _phase_review(candidate_sha)
    evidence["owner_acceptance"] = _phase_owner_acceptance(candidate_sha)
    assert validate_status_document(status) == []

    evidence["independent_review"]["reviewed_sha"] = "b" * 40
    errors = validate_status_document(status)
    assert any(
        "independent review must target the checks' candidate SHA" in error for error in errors
    )

    evidence["independent_review"] = _phase_review(candidate_sha)
    evidence["owner_acceptance"]["accepted_sha"] = "c" * 40
    errors = validate_status_document(status)
    assert any(
        "owner acceptance must target the checks' candidate SHA" in error for error in errors
    )


def test_phase_acceptance_requires_all_mandatory_checks_from_one_run() -> None:
    from tools.governance import evaluate_phase_acceptance

    checks = _phase_checks()
    checks["secret_scan"]["run_id"] = 2
    checks["secret_scan"]["run_url"] = (
        "https://github.com/Mohammad8917/MetaTrader-5.1/actions/runs/2"
    )
    state, reasons = evaluate_phase_acceptance(
        [_finding("CLOSED")],
        checks,
        candidate_sha="a" * 40,
        independent_review=_phase_review(),
        owner_acceptance=_phase_owner_acceptance(),
    )
    assert state == "BLOCKED"
    assert any("one common GitHub Actions run" in reason for reason in reasons)


def test_status_register_rejects_malformed_nested_evidence_types_without_crashing() -> None:
    from tools.governance import validate_status_document

    status = json.loads((ROOT / "docs/IMPLEMENTATION_STATUS.json").read_text(encoding="utf-8"))
    status["phase_acceptance_evidence"]["required_checks"]["quality"]["status"] = ["PASS"]
    errors = validate_status_document(status)
    assert any("quality.status: invalid result" in error for error in errors)

    status = json.loads((ROOT / "docs/IMPLEMENTATION_STATUS.json").read_text(encoding="utf-8"))
    status["phase_acceptance_evidence"]["independent_review"]["state"] = ["APPROVED"]
    errors = validate_status_document(status)
    assert any("independent_review.state: invalid state" in error for error in errors)


def test_closed_evidence_rejects_actions_url_from_another_repository() -> None:
    from tools.governance import validate_finding_registry

    finding = _finding("CLOSED")
    resolution = finding["resolution"]
    assert isinstance(resolution, dict)
    test_evidence = resolution["tests"]
    assert isinstance(test_evidence, list)
    test_evidence[0]["evidence_url"] = "https://github.com/other-owner/other-repo/actions/runs/1"
    errors = validate_finding_registry([finding])
    assert any("evidence URL must identify a GitHub Actions run" in error for error in errors)


def test_status_register_rejects_missing_or_mismatched_finding_ids() -> None:
    from tools.governance import validate_status_document

    status = json.loads((ROOT / "docs/IMPLEMENTATION_STATUS.json").read_text(encoding="utf-8"))
    status["remediation_plan"]["findings"].pop()
    errors = validate_status_document(status)
    assert any("remediation_plan.findings missing ids" in error for error in errors)

    status = json.loads((ROOT / "docs/IMPLEMENTATION_STATUS.json").read_text(encoding="utf-8"))
    status["remediation_plan"]["findings"][0]["status"] = "OPEN"
    errors = validate_status_document(status)
    assert any("status differs" in error for error in errors)


def test_status_register_rejects_duplicate_ids_and_empty_active_registry() -> None:
    from tools.governance import validate_status_document

    status = json.loads((ROOT / "docs/IMPLEMENTATION_STATUS.json").read_text(encoding="utf-8"))
    status["active_findings"].append(dict(status["active_findings"][0]))
    errors = validate_status_document(status)
    assert any("duplicate id" in error for error in errors)

    status = json.loads((ROOT / "docs/IMPLEMENTATION_STATUS.json").read_text(encoding="utf-8"))
    status["active_findings"] = []
    errors = validate_status_document(status)
    assert any("registry must not be empty" in error for error in errors)


def _drawing_spec() -> DrawingObjectSpec:
    from decimal import Decimal

    from contracts.drawing_port import (
        ChartScope,
        DrawingLifecycle,
        DrawingObjectKind,
        DrawingPoint,
        DrawingStyle,
    )

    return DrawingObjectSpec(
        scope=ChartScope(chart_id="chart-1", symbol="EURUSD", timeframe="M5"),
        owner_namespace="mt5-intelligence",
        object_key="swing-high:EURUSD:M5:bar-1700000000000",
        kind=DrawingObjectKind.TREND_LINE,
        points=(
            DrawingPoint(time_unix_ms=1_700_000_000_000, price=Decimal("1.08500")),
            DrawingPoint(time_unix_ms=1_700_000_300_000, price=Decimal("1.08750")),
        ),
        style=DrawingStyle(color="#336699", width_px=2),
        lifecycle=DrawingLifecycle.CONFIRMED,
        source_evidence_id="analysis-evidence-42",
        change_reason="confirmed swing trendline",
    )


def test_drawing_port_contract_is_neutral_typed_and_immutable() -> None:
    from dataclasses import FrozenInstanceError

    from contracts.drawing_port import CreateDrawingRequest, DrawingPort, DrawingStatus

    spec = _drawing_spec()
    request = CreateDrawingRequest(drawing=spec, idempotency_key="create-42")
    assert request.drawing.scope.symbol == "EURUSD"
    assert DrawingStatus.SUCCESS.value == "SUCCESS"
    assert isinstance(DrawingPort, type)
    with pytest.raises(FrozenInstanceError):
        spec.object_key = "mutated"  # type: ignore[misc]


def test_drawing_point_rejects_partial_or_mixed_coordinates() -> None:
    from decimal import Decimal

    from contracts.drawing_port import DrawingPoint

    with pytest.raises(ValueError, match="exactly one complete pair"):
        DrawingPoint(time_unix_ms=100, price=None)
    with pytest.raises(ValueError, match="exactly one complete pair"):
        DrawingPoint(time_unix_ms=100, price=Decimal("1.2"), x_pixel=10, y_pixel=20)
    with pytest.raises(ValueError, match="finite"):
        DrawingPoint(time_unix_ms=100, price=Decimal("NaN"))


def test_drawing_request_rejects_missing_idempotency_and_identity() -> None:
    from contracts.drawing_port import CreateDrawingRequest, DeleteDrawingRequest

    spec = _drawing_spec()
    with pytest.raises(ValueError, match="idempotency_key"):
        CreateDrawingRequest(drawing=spec, idempotency_key=" ")
    with pytest.raises(ValueError, match="owner_namespace"):
        DeleteDrawingRequest(
            scope=spec.scope,
            owner_namespace=" ",
            object_key=spec.object_key,
            expected_revision=None,
            idempotency_key="delete-42",
        )


def test_drawing_contract_rejects_wrong_runtime_types_and_mutable_points() -> None:
    from decimal import Decimal
    from typing import Any, cast

    from contracts.drawing_port import ChartScope, DrawingPoint, DrawingStyle

    with pytest.raises(ValueError, match="non-empty strings"):
        ChartScope(chart_id=cast(Any, None), symbol="EURUSD", timeframe="M5")
    with pytest.raises(ValueError, match="non-negative integer"):
        DrawingPoint(time_unix_ms=True, price=Decimal("1.2"))
    with pytest.raises(ValueError, match="finite Decimal"):
        DrawingPoint(time_unix_ms=100, price=cast(Any, 1.2))
    with pytest.raises(ValueError, match="pixel coordinates must be integers"):
        DrawingPoint(x_pixel=cast(Any, 1.5), y_pixel=20)
    with pytest.raises(ValueError, match="positive integer"):
        DrawingStyle(width_px=True)
    with pytest.raises(ValueError, match="boolean"):
        DrawingStyle(fill=cast(Any, 1))
    with pytest.raises(ValueError, match="DrawingLinePattern"):
        DrawingStyle(line_pattern=cast(Any, "DASH"))

    spec = _drawing_spec()
    with pytest.raises(ValueError, match="immutable tuple"):
        DrawingObjectSpec(
            scope=spec.scope,
            owner_namespace=spec.owner_namespace,
            object_key=spec.object_key,
            kind=spec.kind,
            points=cast(Any, list(spec.points)),
            style=spec.style,
            lifecycle=spec.lifecycle,
            source_evidence_id=spec.source_evidence_id,
            change_reason=spec.change_reason,
        )


def test_drawing_contract_rejects_invalid_revisions_timestamps_and_error_mapping() -> None:
    from typing import Any, cast

    from contracts.drawing_port import (
        DrawingError,
        DrawingErrorCode,
        DrawingObject,
        DrawingResult,
        DrawingStatus,
    )

    spec = _drawing_spec()
    with pytest.raises(ValueError, match="positive integer"):
        DrawingObject(
            spec=spec,
            revision=cast(Any, True),
            created_at_unix_ms=10,
            updated_at_unix_ms=10,
        )
    with pytest.raises(ValueError, match="non-negative integers"):
        DrawingObject(
            spec=spec,
            revision=1,
            created_at_unix_ms=cast(Any, 1.5),
            updated_at_unix_ms=2,
        )
    with pytest.raises(ValueError, match="non-empty string"):
        DrawingError(code=DrawingErrorCode.ADAPTER_FAILURE, message=" ")
    with pytest.raises(ValueError, match="matching error code"):
        DrawingResult(
            status=DrawingStatus.NOT_FOUND,
            error=DrawingError(code=DrawingErrorCode.CONFLICT, message="conflict"),
        )


def test_drawing_requests_reject_boolean_revisions_and_wrong_payloads() -> None:
    from typing import Any, cast

    from contracts.drawing_port import CreateDrawingRequest, UpdateDrawingRequest

    spec = _drawing_spec()
    with pytest.raises(ValueError, match="positive integer"):
        UpdateDrawingRequest(
            drawing=spec,
            expected_revision=cast(Any, True),
            idempotency_key="update-1",
        )
    with pytest.raises(ValueError, match="DrawingObjectSpec"):
        CreateDrawingRequest(drawing=cast(Any, None), idempotency_key="create-1")


def test_drawing_port_dependency_direction_is_allowed_and_reverse_edges_are_rejected(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import tools.check_architecture as checker

    sources = {
        "contracts/__init__.py": "",
        "contracts/drawing_port.py": "from dataclasses import dataclass\n",
        "chart/__init__.py": "",
        "chart/planner.py": "from contracts.drawing_port import DrawingPort\n",
        "mt5/__init__.py": "",
        "mt5/graphical_objects/__init__.py": "",
        "mt5/graphical_objects/adapter.py": "from contracts.drawing_port import DrawingPort\n",
    }
    paths = []
    for relative, content in sources.items():
        path = tmp_path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        paths.append(path)

    monkeypatch.setattr(checker, "ROOT", tmp_path)
    assert checker.check_python_architecture(paths) == []

    (tmp_path / "chart/planner.py").write_text(
        "from mt5.graphical_objects import adapter\n", encoding="utf-8"
    )
    (tmp_path / "mt5/graphical_objects/adapter.py").write_text(
        "from chart.planner import DrawingPlan\n", encoding="utf-8"
    )
    failures = checker.check_python_architecture(paths)
    assert any("chart" in item and "forbidden dependency 'mt5" in item for item in failures)
    assert any("mt5" in item and "forbidden dependency 'chart" in item for item in failures)


def test_drawing_contract_package_cannot_depend_on_product_modules(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import tools.check_architecture as checker

    contract = tmp_path / "contracts" / "drawing_port.py"
    chart = tmp_path / "chart.py"
    contract.parent.mkdir(parents=True)
    contract.write_text("from chart import DrawingPlan\n", encoding="utf-8")
    chart.write_text("class DrawingPlan: ...\n", encoding="utf-8")
    monkeypatch.setattr(checker, "ROOT", tmp_path)
    failures = checker.check_python_architecture([contract, chart])
    assert any("contracts" in item and "forbidden dependency 'chart" in item for item in failures)

    import ast

    assert checker.forbidden_external_imports("contracts", ast.parse("import socket"), set()) == [
        "socket"
    ]
    assert checker.forbidden_external_imports(
        "contracts", ast.parse("import MetaTrader5"), set()
    ) == ["MetaTrader5"]


def test_governance_cli_validates_register_and_keeps_eligibility_blocked() -> None:
    structural = subprocess.run(
        [sys.executable, "tools/governance.py"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert structural.returncode == 0, structural.stdout + structural.stderr
    assert "Phase acceptance: BLOCKED" in structural.stdout

    eligibility = subprocess.run(
        [sys.executable, "tools/governance.py", "--require-eligible"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert eligibility.returncode == 1
    assert "Phase acceptance: BLOCKED" in eligibility.stdout
    assert "GOV-FIX-002" in eligibility.stdout
