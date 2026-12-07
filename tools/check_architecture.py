"""Repository engineering support tools."""

from __future__ import annotations

import ast
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRODUCTION_ROOTS = {
    "core",
    "mt5",
    "analysis",
    "signals",
    "chart",
    "telegram",
    "storage",
    "monitoring",
    "backtesting",
    "scripts",
}
ALLOWED = {
    "core": {"core"},
    "mt5": {"core", "mt5"},
    "analysis": {"core", "analysis"},
    "signals": {"core", "analysis", "signals"},
    "chart": {"core", "analysis", "signals", "chart"},
    "telegram": {"core", "signals", "telegram"},
    "storage": {"core", "storage"},
    "monitoring": {"core", "monitoring"},
    "backtesting": {"core", "analysis", "signals", "backtesting"},
    "scripts": PRODUCTION_ROOTS,
}
ANALYSIS_FORBIDDEN_IMPORTS = {
    "MetaTrader5",
    "socket",
    "requests",
    "httpx",
    "aiohttp",
    "urllib",
    "sqlite3",
    "sqlalchemy",
    "psycopg",
    "pymysql",
}


def tracked_files() -> list[Path]:
    result = subprocess.run(
        ["git", "ls-files"], cwd=ROOT, check=True, capture_output=True, text=True
    )
    return [
        ROOT / item
        for item in result.stdout.splitlines()
        if Path(item).parts
        and Path(item).parts[0] in PRODUCTION_ROOTS
        and Path(item).suffix == ".py"
        and (ROOT / item).is_file()
    ]


def imported_roots(tree: ast.AST) -> list[tuple[str, str]]:
    imports: list[tuple[str, str]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.extend((alias.name, alias.name.split(".", 1)[0]) for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.append((node.module, node.module.split(".", 1)[0]))
    return imports


def check_file(path: Path) -> list[str]:
    relative = path.relative_to(ROOT)
    owner = relative.parts[0]
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(relative))
    except (SyntaxError, UnicodeDecodeError) as exc:
        return [f"{relative}: cannot parse Python source: {exc}"]

    errors: list[str] = []
    for imported, imported_root in imported_roots(tree):
        if imported_root in PRODUCTION_ROOTS and imported_root not in ALLOWED[owner]:
            errors.append(
                f"{relative}: forbidden dependency {imported!r} "
                f"({owner} may import only {sorted(ALLOWED[owner])})"
            )
        if owner == "analysis" and imported_root in ANALYSIS_FORBIDDEN_IMPORTS:
            errors.append(
                f"{relative}: analysis must remain terminal/network/persistence "
                f"independent: {imported}"
            )
        parts = imported.split(".")
        if imported_root in PRODUCTION_ROOTS and imported_root != owner:
            if any(part.startswith("_") and not part.startswith("__") for part in parts[1:]):
                errors.append(f"{relative}: cross-module private import is forbidden: {imported}")
    return errors


def main() -> int:
    files = tracked_files()
    failures = [error for path in files for error in check_file(path)]
    if failures:
        print(chr(10).join(failures), file=sys.stderr)
        return 1
    print(f"Architecture import check passed for {len(files)} tracked production Python files.")
    if not files:
        print(
            "No production Python files exist yet; this is a valid Stage 0 baseline, "
            "not implementation evidence."
        )
    print(
        "Note: dynamic imports, runtime dependency injection, and MQL5 include edges "
        "require separate review."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
