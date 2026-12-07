"""Executable checks for the Stage 0 engineering baseline."""

from __future__ import annotations

import json
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest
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


def test_status_register_blocks_production_batches() -> None:
    status = json.loads((ROOT / "docs/IMPLEMENTATION_STATUS.json").read_text(encoding="utf-8"))
    assert status["stage"] == "STAGE_0_ENGINEERING_FOUNDATION"
    assert status["accepted_batches"] == []
    assert status["active_production_batch"] is None
    assert status["production_implementation_started"] is False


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
    }
    if status == "CLOSED":
        item["resolution"] = {
            "commit": "a" * 40,
            "tests": [
                {
                    "command": "pytest tests/test_stage0_governance.py",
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
                "commit": "a" * 40,
                "result": "PASS",
            },
        }
    return item


def test_zero_carryover_blocks_open_finding() -> None:
    from tools.governance import evaluate_phase_acceptance

    state, reasons = evaluate_phase_acceptance(
        [_finding()],
        {"quality": "PASS"},
        independent_review="APPROVED",
        owner_acceptance=True,
    )
    assert state == "BLOCKED"
    assert any("TEST-001" in reason for reason in reasons)


def test_zero_carryover_rejects_missing_owner_and_scope() -> None:
    from tools.governance import validate_finding_registry

    finding = _finding()
    finding["owner"] = ""
    finding["scope"] = ""
    errors = validate_finding_registry([finding])
    assert any("missing owner" in error for error in errors)
    assert any("missing scope" in error for error in errors)


def test_zero_carryover_rejects_closed_without_resolution_commit() -> None:
    from tools.governance import validate_finding_registry

    finding = _finding("CLOSED")
    finding["resolution"] = {"commit": "not-a-sha", "tests": ["pytest"]}
    errors = validate_finding_registry([finding])
    assert any("invalid resolving commit SHA" in error for error in errors)
    assert any("independent verification" in error for error in errors)


def test_zero_carryover_rejects_owner_as_independent_verifier() -> None:
    from tools.governance import validate_finding_registry

    finding = _finding("CLOSED")
    resolution = finding["resolution"]
    assert isinstance(resolution, dict)
    verification = resolution["independent_verification"]
    assert isinstance(verification, dict)
    verification["verifier"] = "producer"
    assert any("independent of owner" in error for error in validate_finding_registry([finding]))


def test_zero_carryover_rejects_failed_or_missing_required_checks() -> None:
    from tools.governance import evaluate_phase_acceptance

    state, reasons = evaluate_phase_acceptance(
        [_finding("CLOSED")],
        {"quality": "PASS", "security": "FAIL"},
        independent_review="APPROVED",
        owner_acceptance=True,
    )
    assert state == "BLOCKED"
    assert any("security" in reason for reason in reasons)


def test_zero_carryover_requires_independent_review_and_owner_acceptance() -> None:
    from tools.governance import evaluate_phase_acceptance

    state, reasons = evaluate_phase_acceptance(
        [_finding("CLOSED")],
        {"quality": "PASS"},
        independent_review="NOT_RECORDED",
        owner_acceptance=False,
    )
    assert state == "BLOCKED"
    assert any("independent review" in reason for reason in reasons)
    assert any("owner acceptance" in reason for reason in reasons)


def test_zero_carryover_allows_eligible_only_with_complete_evidence() -> None:
    from tools.governance import evaluate_phase_acceptance

    state, reasons = evaluate_phase_acceptance(
        [_finding("CLOSED")],
        {"quality": "PASS", "security": "PASS"},
        independent_review="APPROVED",
        owner_acceptance=True,
    )
    assert state == "ELIGIBLE"
    assert reasons == []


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
