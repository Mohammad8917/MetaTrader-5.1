"""Read-only local Windows/MetaTrader 5 connectivity probe.

This script never places, modifies, or closes trades and never changes chart objects.
It does not accept or print passwords, tokens, server names, account names, or terminal paths.
"""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def _mask_login(value: object) -> str | None:
    if value is None:
        return None
    digits = str(value)
    if not digits.isdigit():
        return "present"
    if len(digits) <= 4:
        return "*" * len(digits)
    return "*" * (len(digits) - 4) + digits[-4:]


def main() -> int:
    report: dict[str, Any] = {
        "probe": "windows_mt5_live_read_only",
        "started_utc": datetime.now(UTC).isoformat(),
        "python_version": sys.version.split()[0],
        "platform": sys.platform,
        "checks": {},
        "safety": {
            "trading_operations_performed": False,
            "chart_objects_modified": False,
            "credentials_collected": False,
            "terminal_shutdown_requested": False,
        },
    }

    try:
        import MetaTrader5 as mt5
    except Exception as exc:
        report["checks"]["package_import"] = {
            "passed": False,
            "error_type": type(exc).__name__,
        }
        return _write_report(report, 2)

    report["checks"]["package_import"] = {
        "passed": True,
        "package_version": getattr(mt5, "__version__", "unknown"),
    }

    initialized = False
    exit_code = 0
    try:
        initialized = bool(mt5.initialize())
        report["checks"]["terminal_initialize"] = {"passed": initialized}
        if not initialized:
            # Do not print mt5.last_error(): keep diagnostics free of environment details.
            report["checks"]["terminal_initialize"]["error"] = (
                "initialize_failed; inspect local MT5 terminal state"
            )
            exit_code = 3
        else:
            terminal = mt5.terminal_info()
            account = mt5.account_info()
            version = mt5.version()

            terminal_ok = terminal is not None
            account_ok = account is not None
            connected = bool(getattr(terminal, "connected", False)) if terminal_ok else False

            report["checks"]["terminal_info"] = {
                "passed": terminal_ok,
                "connected": connected,
                "trade_allowed": (
                    bool(getattr(terminal, "trade_allowed", False))
                    if terminal_ok
                    else None
                ),
            }
            report["checks"]["account_info"] = {
                "passed": account_ok,
                "login_masked": (
                    _mask_login(getattr(account, "login", None))
                    if account_ok
                    else None
                ),
                "trade_mode_code": (
                    int(getattr(account, "trade_mode", -1)) if account_ok else None
                ),
                "currency_code": (
                    str(getattr(account, "currency", "")) if account_ok else None
                ),
            }
            report["checks"]["terminal_version"] = {
                "passed": version is not None,
                "version": list(version) if version is not None else None,
            }

            try:
                report["checks"]["symbols_inventory"] = {
                    "passed": True,
                    "visible_symbols_count": int(mt5.symbols_total()),
                }
            except Exception as exc:
                report["checks"]["symbols_inventory"] = {
                    "passed": False,
                    "error_type": type(exc).__name__,
                }

            symbol = input(
                "Optional: enter one already-known MT5 symbol for read-only tick/history checks "
                "(press Enter to skip): "
            ).strip()
            if symbol:
                symbol_info = mt5.symbol_info(symbol)
                tick = mt5.symbol_info_tick(symbol)
                rates = mt5.copy_rates_from_pos(symbol, mt5.TIMEFRAME_M1, 0, 3)
                report["checks"]["optional_symbol_read"] = {
                    "symbol": symbol,
                    "symbol_info_found": symbol_info is not None,
                    "tick_found": tick is not None,
                    "m1_bars_returned": int(len(rates)) if rates is not None else 0,
                    "passed": (
                        symbol_info is not None
                        and tick is not None
                        and rates is not None
                        and len(rates) > 0
                    ),
                }
            else:
                report["checks"]["optional_symbol_read"] = {"skipped": True}

            if not (terminal_ok and connected and account_ok and version is not None):
                exit_code = 4
            elif symbol and not report["checks"]["optional_symbol_read"]["passed"]:
                exit_code = 5
    except Exception as exc:
        report["checks"]["runtime"] = {
            "passed": False,
            "error_type": type(exc).__name__,
        }
        exit_code = 6
    finally:
        if initialized:
            try:
                mt5.shutdown()
                report["safety"]["terminal_shutdown_requested"] = True
            except Exception:
                report["safety"]["terminal_shutdown_requested"] = False

    report["finished_utc"] = datetime.now(UTC).isoformat()
    return _write_report(report, exit_code)


def _write_report(report: dict[str, Any], exit_code: int) -> int:
    report["finished_utc"] = report.get("finished_utc") or datetime.now(UTC).isoformat()
    desktop = Path.home() / "Desktop"
    destination_dir = desktop if desktop.is_dir() else Path.cwd()
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    destination = destination_dir / f"mt5_live_probe_{stamp}.json"
    try:
        payload = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
        destination.write_text(payload, encoding="utf-8")
        print(f"Report saved: {destination}")
    except OSError as exc:
        print(f"Could not save report ({type(exc).__name__}); sanitized report follows:")
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return max(exit_code, 7)
    print(f"Probe exit code: {exit_code}")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
