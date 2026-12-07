"""Static architecture checks for Python imports and MQL5 include boundaries."""

from __future__ import annotations

import ast
import importlib.util
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYTHON_ROOTS = {
    "core",
    "contracts",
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
    "contracts": {"contracts"},
    "mt5": {"core", "contracts", "mt5"},
    "analysis": {"core", "analysis"},
    "signals": {"core", "analysis", "signals"},
    "chart": {"core", "contracts", "analysis", "signals", "chart"},
    "telegram": {"core", "signals", "telegram"},
    "storage": {"core", "storage"},
    "monitoring": {"core", "monitoring"},
    "backtesting": {"core", "analysis", "signals", "backtesting"},
    "scripts": PYTHON_ROOTS,
}
FORBIDDEN_IO_IMPORTS = {
    "socket",
    "requests",
    "httpx",
    "aiohttp",
    "urllib",
    "http",
    "urllib3",
    "ftplib",
    "smtplib",
    "telnetlib",
    "xmlrpc",
    "websocket",
    "websockets",
    "grpc",
    "zmq",
    "paramiko",
    "sqlite3",
    "sqlalchemy",
    "psycopg",
    "psycopg2",
    "pymysql",
    "mysql",
    "pymongo",
    "motor",
    "redis",
    "asyncpg",
    "pyodbc",
    "oracledb",
    "duckdb",
    "subprocess",
    "ctypes",
}
FORBIDDEN_EXTERNAL_IMPORTS = {
    "core": FORBIDDEN_IO_IMPORTS,
    "contracts": FORBIDDEN_IO_IMPORTS | {"MetaTrader5"},
    "analysis": FORBIDDEN_IO_IMPORTS | {"MetaTrader5"},
    "signals": FORBIDDEN_IO_IMPORTS | {"MetaTrader5"},
    "chart": FORBIDDEN_IO_IMPORTS | {"MetaTrader5"},
}


def git_files() -> list[str]:
    result = subprocess.run(
        ["git", "ls-files"], cwd=ROOT, check=True, capture_output=True, text=True
    )
    return result.stdout.splitlines()


def python_module_name(path: Path) -> str:
    relative = path.relative_to(ROOT).with_suffix("")
    parts = list(relative.parts)
    if parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)


def longest_local_module(name: str, modules: set[str]) -> str | None:
    parts = name.split(".")
    for end in range(len(parts), 0, -1):
        candidate = ".".join(parts[:end])
        if candidate in modules:
            return candidate
    return None


def resolve_python_imports(
    path: Path, tree: ast.AST, modules: set[str]
) -> tuple[set[str], list[str]]:
    targets: set[str] = set()
    errors: list[str] = []
    package = python_module_name(path)
    if path.name != "__init__.py":
        package = package.rpartition(".")[0]

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                target = longest_local_module(alias.name, modules)
                if alias.name.split(".", 1)[0] in PYTHON_ROOTS and target is None:
                    errors.append(
                        f"{path.relative_to(ROOT)}: unresolved internal import {alias.name}"
                    )
                elif target:
                    targets.add(target)
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                try:
                    base = importlib.util.resolve_name(
                        "." * node.level + (node.module or ""), package
                    )
                except ImportError:
                    errors.append(
                        f"{path.relative_to(ROOT)}: invalid relative import at line {node.lineno}"
                    )
                    continue
            else:
                base = node.module or ""

            base_target = longest_local_module(base, modules) if base else None
            candidates: set[str] = set()
            for alias in node.names:
                if alias.name == "*":
                    continue
                candidate = f"{base}.{alias.name}" if base else alias.name
                resolved = longest_local_module(candidate, modules)
                if resolved and resolved != base_target:
                    candidates.add(resolved)
            if candidates:
                targets.update(candidates)
            elif base_target:
                targets.add(base_target)
            elif base.split(".", 1)[0] in PYTHON_ROOTS:
                errors.append(f"{path.relative_to(ROOT)}: unresolved internal import {base!r}")

    return targets, errors


def dynamic_imports(path: Path, tree: ast.AST) -> tuple[set[str], list[str]]:
    importlib_aliases = {"importlib"}
    import_module_aliases: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name == "importlib":
                    importlib_aliases.add(alias.asname or "importlib")
        elif isinstance(node, ast.ImportFrom) and node.module == "importlib":
            for alias in node.names:
                if alias.name == "import_module":
                    import_module_aliases.add(alias.asname or alias.name)

    targets: set[str] = set()
    errors: list[str] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        is_dynamic = (
            isinstance(node.func, ast.Name)
            and node.func.id in {"__import__", *import_module_aliases}
        ) or (
            isinstance(node.func, ast.Attribute)
            and node.func.attr == "import_module"
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id in importlib_aliases
        )
        if not is_dynamic:
            continue
        if (
            not node.args
            or not isinstance(node.args[0], ast.Constant)
            or not isinstance(node.args[0].value, str)
        ):
            errors.append(
                f"{path.relative_to(ROOT)}:{node.lineno}: dynamic import target must be a "
                "constant string or receive an explicit architecture review"
            )
        else:
            targets.add(node.args[0].value)
    return targets, errors


def find_cycles(graph: dict[str, set[str]]) -> list[list[str]]:
    state: dict[str, int] = {}
    stack: list[str] = []
    cycles: list[list[str]] = []

    def visit(node: str) -> None:
        state[node] = 1
        stack.append(node)
        for target in sorted(graph.get(node, set())):
            if target not in graph:
                continue
            if state.get(target, 0) == 0:
                visit(target)
            elif state.get(target) == 1:
                start = stack.index(target)
                cycle = stack[start:] + [target]
                if cycle not in cycles:
                    cycles.append(cycle)
        stack.pop()
        state[node] = 2

    for node in sorted(graph):
        if state.get(node, 0) == 0:
            visit(node)
    return cycles


def forbidden_external_imports(owner: str, tree: ast.AST, dynamic: set[str]) -> list[str]:
    forbidden_roots = FORBIDDEN_EXTERNAL_IMPORTS.get(owner, set())
    if not forbidden_roots:
        return []

    imported: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name.split(".", 1)[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module.split(".", 1)[0])
    imported.update(target.split(".", 1)[0] for target in dynamic)

    return sorted(imported & forbidden_roots)


def check_python_architecture(files: list[Path]) -> list[str]:
    modules = {python_module_name(path) for path in files}
    graph: dict[str, set[str]] = {module: set() for module in modules}
    errors: list[str] = []
    for path in files:
        relative = path.relative_to(ROOT)
        owner = relative.parts[0]
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(relative))
        except (SyntaxError, UnicodeDecodeError) as exc:
            errors.append(f"{relative}: cannot parse Python source: {exc}")
            continue

        targets, import_errors = resolve_python_imports(path, tree, modules)
        errors.extend(import_errors)
        dynamic_targets, dynamic_errors = dynamic_imports(path, tree)
        errors.extend(dynamic_errors)
        for forbidden in forbidden_external_imports(owner, tree, dynamic_targets):
            errors.append(
                f"{relative}: {owner} must not import forbidden external dependency: {forbidden}"
            )
        for dynamic_target in dynamic_targets:
            resolved = longest_local_module(dynamic_target, modules)
            if dynamic_target.split(".", 1)[0] in PYTHON_ROOTS and resolved is None:
                errors.append(f"{relative}: unresolved dynamic internal import {dynamic_target!r}")
            elif resolved:
                targets.add(resolved)
        graph[python_module_name(path)].update(targets)

        for imported in targets:
            imported_root = imported.split(".", 1)[0]
            if imported_root != owner and imported_root not in ALLOWED[owner]:
                errors.append(
                    f"{relative}: forbidden dependency {imported!r} "
                    f"({owner} may import only {sorted(ALLOWED[owner])})"
                )
            parts = imported.split(".")
            if imported_root != owner and any(
                part.startswith("_") and not part.startswith("__") for part in parts[1:]
            ):
                errors.append(f"{relative}: cross-module private import is forbidden: {imported}")

    for cycle in find_cycles(graph):
        errors.append(f"Python import cycle detected: {' -> '.join(cycle)}")
    return errors


def tracked_mql5_files(files: list[str]) -> dict[str, Path]:
    result: dict[str, Path] = {}
    for item in files:
        path = Path(item)
        if path.parts and path.parts[0] == "mql5" and path.suffix.lower() in {".mq5", ".mqh"}:
            result[item.replace("\\", "/")] = ROOT / path
    return result


def resolve_mql5_include(source: Path, include: str) -> str | None:
    relative = Path(include.replace("\\", "/"))
    candidates = [
        source.parent / relative,
        ROOT / "mql5" / relative,
        ROOT / "mql5" / "Include" / relative,
    ]
    for candidate in candidates:
        try:
            resolved = candidate.resolve()
            project_relative = resolved.relative_to(ROOT.resolve()).as_posix()
        except ValueError:
            continue
        if resolved.is_file():
            return project_relative
    return None


def check_mql5_includes(files: list[str]) -> list[str]:
    tracked = tracked_mql5_files(files)
    graph: dict[str, set[str]] = {path: set() for path in tracked}
    errors: list[str] = []
    include_pattern = re.compile(r'^\s*#\s*include\s+"([^"]+)"', re.MULTILINE)

    for relative, path in tracked.items():
        try:
            source = path.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            errors.append(f"{relative}: cannot decode MQL5 source: {exc}")
            continue
        for include in include_pattern.findall(source):
            resolved = resolve_mql5_include(path, include)
            if resolved is None:
                errors.append(f"{relative}: quoted MQL5 include does not resolve: {include}")
            elif resolved in graph:
                graph[relative].add(resolved)

    for cycle in find_cycles(graph):
        errors.append(f"MQL5 include cycle detected: {' -> '.join(cycle)}")
    return errors


def main() -> int:
    files = git_files()
    python_files = [
        ROOT / item
        for item in files
        if Path(item).parts
        and Path(item).parts[0] in PYTHON_ROOTS
        and Path(item).suffix == ".py"
        and (ROOT / item).is_file()
    ]
    failures = check_python_architecture(python_files)
    failures.extend(check_mql5_includes(files))
    if failures:
        print(chr(10).join(failures), file=sys.stderr)
        return 1

    print(
        f"Architecture checks passed: {len(python_files)} tracked Python files across "
        f"production and contract roots; "
        f"{len(tracked_mql5_files(files))} tracked MQL5 source files."
    )
    has_product_python = any(
        path.relative_to(ROOT).parts[0] != "contracts" for path in python_files
    )
    if not has_product_python and not tracked_mql5_files(files):
        print(
            "No product production modules exist yet; the neutral contracts package is a "
            "Stage 0 architecture artifact, not implementation evidence."
        )
    print(
        "Static checks cover direct/relative imports, constant dynamic imports, Python cycles, "
        "quoted MQL5 include resolution and include cycles. Runtime dependency injection and "
        "non-constant dynamic imports require separate review."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
