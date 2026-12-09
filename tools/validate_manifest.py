"""Validate planned production inventory against README, status register and Git tree."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRODUCTION_ROOTS = {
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
PRODUCTION_SUFFIXES = {".py", ".mq5", ".mqh", ".sql"}
REQUIRED_SUPPORT = [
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
    "contracts/__init__.py",
    "contracts/drawing_port.py",
    "tools/__init__.py",
    "tools/check_architecture.py",
    "tools/validate_manifest.py",
    "tests/conftest.py",
    "tests/test_stage0_governance.py",
]


def read_batch_inventory(text: str) -> dict[int, list[str]]:
    start = text.index("## Revised production allocation")
    section = text[start:]
    result: dict[int, list[str]] = {}
    headings = list(re.finditer(r"^### Batch (\d+)\b", section, re.MULTILINE))
    for index, heading in enumerate(headings):
        batch = int(heading.group(1))
        end = headings[index + 1].start() if index + 1 < len(headings) else len(section)
        block = section[heading.end() : end]
        paths = re.findall(r"^\|\s*\d+\s*\|\s*\x60([^\x60]+)\x60\s*\|", block, re.MULTILINE)
        result[batch] = paths
    return result


def read_readme_production_paths(text: str) -> set[str]:
    marker = chr(96) * 3 + "text"
    start = text.find(marker)
    if start < 0:
        raise ValueError("README repository tree text block was not found")
    start = text.find(chr(10), start) + 1
    end = text.find(chr(96) * 3, start)
    if end < 0:
        raise ValueError("README repository tree block is not closed")
    tree = text[start:end]
    stack: list[str] = []
    paths: set[str] = set()
    for line in tree.splitlines():
        item = re.match(r"^((?:│   |    )*)(?:├──|└──)\s+(.+?)\s*$", line)
        if not item:
            continue
        depth = len(item.group(1)) // 4
        while len(stack) > depth:
            stack.pop()
        name = item.group(2).split("#", 1)[0].strip()
        is_directory = name.endswith("/")
        name = name.rstrip("/")
        if not name:
            continue
        full = "/".join([*stack, name])
        parts = Path(full).parts
        if (
            len(parts) > 1
            and parts[0] in PRODUCTION_ROOTS
            and Path(name).suffix in PRODUCTION_SUFFIXES
        ):
            paths.add(full)
        if is_directory:
            stack.append(name)
    return paths


def tracked_production_paths() -> set[str]:
    result = subprocess.run(
        ["git", "ls-files"], cwd=ROOT, check=True, capture_output=True, text=True
    )
    return {
        item
        for item in result.stdout.splitlines()
        if Path(item).parts
        and Path(item).parts[0] in PRODUCTION_ROOTS
        and Path(item).suffix in PRODUCTION_SUFFIXES
    }


def main() -> int:
    manifest = (ROOT / "docs/FILE_MANIFEST.md").read_text(encoding="utf-8")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    status = json.loads((ROOT / "docs/IMPLEMENTATION_STATUS.json").read_text(encoding="utf-8"))
    batches = read_batch_inventory(manifest)
    all_paths = [path for paths in batches.values() for path in paths]
    unique_paths = set(all_paths)
    expected_sizes = [10] * 18 + [9]
    actual_sizes = [len(batches[key]) for key in sorted(batches)]

    errors: list[str] = []
    if sorted(batches) != list(range(1, 20)):
        errors.append(f"Expected batch IDs 1..19; found {sorted(batches)}")
    if actual_sizes != expected_sizes:
        errors.append(f"Expected batch sizes {expected_sizes}; found {actual_sizes}")
    if len(all_paths) != 189 or len(unique_paths) != 189:
        errors.append(
            f"Expected 189 unique production paths; rows={len(all_paths)}, "
            f"unique={len(unique_paths)}"
        )
    duplicates = sorted({path for path in all_paths if all_paths.count(path) > 1})
    if duplicates:
        errors.append(f"Duplicate paths in revised allocation: {duplicates}")

    fixed_batch_01 = [
        "core/__init__.py",
        "core/contracts.py",
        "core/errors.py",
        "core/status.py",
        "core/events.py",
        "core/bus.py",
        "core/dispatcher.py",
        "mt5/__init__.py",
        "mt5/connection/__init__.py",
        "mt5/connection/client.py",
    ]
    if batches.get(1) != fixed_batch_01:
        errors.append("Batch 01 no longer matches the owner-fixed ten-file allocation.")

    readme_paths = read_readme_production_paths(readme)
    if readme_paths != unique_paths:
        errors.append(
            f"README/Manifest mismatch: missing from README={sorted(unique_paths - readme_paths)}; "
            f"extra in README={sorted(readme_paths - unique_paths)}"
        )

    accepted = status.get("accepted_batches", [])
    if accepted != list(range(1, len(accepted) + 1)):
        errors.append(f"Accepted batches must be a contiguous prefix; found {accepted}")
    if any(batch not in batches for batch in accepted):
        errors.append("Status register contains an unknown accepted batch.")
    expected_actual = {path for batch in accepted for path in batches[batch]}
    actual = tracked_production_paths()
    if actual != expected_actual:
        errors.append(
            f"Git/accepted-batch mismatch: missing={sorted(expected_actual - actual)}; "
            f"unapproved={sorted(actual - expected_actual)}"
        )
    expected_started = bool(accepted or status.get("active_production_batch"))
    if status.get("production_implementation_started") != expected_started:
        errors.append(
            "production_implementation_started does not match accepted/active batch state."
        )

    for path in REQUIRED_SUPPORT:
        if not (ROOT / path).is_file():
            errors.append(f"Required Stage 0 supporting file missing: {path}")

    if errors:
        print(chr(10).join(f"ERROR: {error}" for error in errors), file=sys.stderr)
        return 1
    print(
        "Manifest validation passed: 189 unique planned files, 19 batches, "
        "README parity, and Git parity with accepted batches."
    )
    print(f"Accepted production batches: {accepted}; tracked production files: {len(actual)}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
