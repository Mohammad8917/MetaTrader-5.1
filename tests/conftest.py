"""Shared pytest configuration for deterministic, offline tests."""

from __future__ import annotations

import pytest


def pytest_configure() -> None:
    pytest.register_assert_rewrite("tests.helpers")


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--run-live-mt5",
        action="store_true",
        default=False,
        help="run tests requiring an explicitly configured real MetaTrader 5 terminal",
    )


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    if config.getoption("--run-live-mt5"):
        return
    skip_live = pytest.mark.skip(
        reason="requires explicit --run-live-mt5 and a configured terminal"
    )
    for item in items:
        if "live_mt5" in item.keywords:
            item.add_marker(skip_live)
