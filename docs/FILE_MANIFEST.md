# File Implementation Manifest

**Repository:** Mohammad8917/MetaTrader-5.1  
**Status:** Approved planning proposal; implementation has not started  
**Project version baseline:** 0.1.0 (proposed)  
**Python target:** 3.11.x (provisional; must pass Windows + MetaTrader5 wheel compatibility gate before pinning)  
**Required author metadata:** hasanzadeh

## Counting rules

- A batch contains exactly 10 production implementation files, except the final batch which may contain fewer if the final production-file count is not divisible by ten.
- Test files, configuration, CI, documentation, fixtures and generated artifacts are supporting files and are not counted among the 10 production files.
- No placeholder or empty production modules are accepted as completed implementation.
- Existing README paths are the source inventory. A new production path requires an approved manifest update before implementation.
- Batch 01 is fixed below. Remaining production paths follow the existing dependency-oriented README order.
- MQL5 and SQL files count as production files. Test files do not.

## Batch 01 — Core contracts and first MT5 adapter

| # | Path | Sole responsibility |
|---:|---|---|
| 1 | `core/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 2 | `core/contracts.py` | قراردادها و DTO/Protocol مشترک |
| 3 | `core/errors.py` | طبقه‌بندی خطا |
| 4 | `core/status.py` | واژگان وضعیت عملیات |
| 5 | `core/events.py` | Envelope و قرارداد رویداد |
| 6 | `core/bus.py` | انتقال و اشتراک رویداد |
| 7 | `core/dispatcher.py` | مسیریابی Handler |
| 8 | `mt5/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 9 | `mt5/connection/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 10 | `mt5/connection/client.py` | آداپتور فراخوانی MT5 |

**Dependencies:** standard library only for Core; MT5 adapter may depend on the approved Core public contracts and the official MetaTrader5 package behind a narrow adapter boundary. Core must never import MT5.

## Complete production-file allocation

### Batch 01 — Core and connection foundation

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `core/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 2 | `core/contracts.py` | قراردادها و DTO/Protocol مشترک |
| 3 | `core/errors.py` | طبقه‌بندی خطا |
| 4 | `core/status.py` | واژگان وضعیت عملیات |
| 5 | `core/events.py` | Envelope و قرارداد رویداد |
| 6 | `core/bus.py` | انتقال و اشتراک رویداد |
| 7 | `core/dispatcher.py` | مسیریابی Handler |
| 8 | `mt5/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 9 | `mt5/connection/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 10 | `mt5/connection/client.py` | آداپتور فراخوانی MT5 |

### Batch 02 — Dependency sequence 2

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `scripts/probe_mt5.py` | مسئولیت محدود به قابلیت probe mt5 |
| 2 | `scripts/probe_symbols.py` | مسئولیت محدود به قابلیت probe symbols |
| 3 | `scripts/probe_history.py` | مسئولیت محدود به قابلیت probe history |
| 4 | `scripts/probe_timezone.py` | مسئولیت محدود به قابلیت probe timezone |
| 5 | `scripts/probe_orders.py` | مسئولیت محدود به قابلیت probe orders |
| 6 | `scripts/run_live.py` | مسئولیت محدود به قابلیت run live |
| 7 | `scripts/run_backtest.py` | مسئولیت محدود به قابلیت run backtest |
| 8 | `mt5/connection/reconnect.py` | سیاست بازیابی اتصال |
| 9 | `mt5/terminal/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 10 | `mt5/terminal/terminal_info.py` | مسئولیت محدود به قابلیت terminal info |

### Batch 03 — Dependency sequence 3

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `mt5/terminal/terminal_state.py` | مسئولیت محدود به قابلیت terminal state |
| 2 | `mt5/terminal/terminal_events.py` | مسئولیت محدود به قابلیت terminal events |
| 3 | `mt5/symbol_metadata/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 4 | `mt5/symbol_metadata/models.py` | مدل مشخصات نماد |
| 5 | `mt5/symbol_metadata/discovery.py` | کشف نماد |
| 6 | `mt5/market_data/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 7 | `mt5/market_data/timeframes.py` | شناسه و نگاشت تایم‌فریم |
| 8 | `mt5/market_data/timeutil.py` | قواعد زمان و UTC |
| 9 | `mt5/market_data/candles.py` | دریافت کندل |
| 10 | `mt5/market_data/ticks.py` | دریافت Tick |

### Batch 04 — Dependency sequence 4

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `mt5/market_data/validator.py` | اعتبارسنجی ورودی و خروجی |
| 2 | `mt5/market_data/adaptive_lookback.py` | مسئولیت محدود به قابلیت adaptive lookback |
| 3 | `mt5/market_watch/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 4 | `mt5/market_watch/symbols.py` | مسئولیت محدود به قابلیت symbols |
| 5 | `mt5/market_watch/quotes.py` | مسئولیت محدود به قابلیت quotes |
| 6 | `mt5/market_watch/statistics.py` | مسئولیت محدود به قابلیت statistics |
| 7 | `mt5/market_watch/tick_chart.py` | مسئولیت محدود به قابلیت tick chart |
| 8 | `mt5/market_depth/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 9 | `mt5/market_depth/subscription.py` | مسئولیت محدود به قابلیت subscription |
| 10 | `mt5/market_depth/order_book.py` | مسئولیت محدود به قابلیت order book |

### Batch 05 — Dependency sequence 5

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `mt5/market_depth/depth_events.py` | مسئولیت محدود به قابلیت depth events |
| 2 | `mt5/indicators/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 3 | `mt5/indicators/registry.py` | مسئولیت محدود به قابلیت registry |
| 4 | `mt5/indicators/builtin.py` | مسئولیت محدود به قابلیت builtin |
| 5 | `mt5/indicators/custom.py` | مسئولیت محدود به قابلیت custom |
| 6 | `mt5/indicators/handles.py` | مسئولیت محدود به قابلیت handles |
| 7 | `mt5/indicators/values.py` | مسئولیت محدود به قابلیت values |
| 8 | `mt5/chart_tools/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 9 | `mt5/chart_tools/chart_manager.py` | مسئولیت محدود به قابلیت chart manager |
| 10 | `mt5/chart_tools/chart_properties.py` | مسئولیت محدود به قابلیت chart properties |

### Batch 06 — Dependency sequence 6

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `mt5/chart_tools/templates.py` | مسئولیت محدود به قابلیت templates |
| 2 | `mt5/chart_tools/profiles.py` | مسئولیت محدود به قابلیت profiles |
| 3 | `mt5/chart_tools/timeframes.py` | شناسه و نگاشت تایم‌فریم |
| 4 | `mt5/graphical_objects/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 5 | `mt5/graphical_objects/object_manager.py` | مسئولیت محدود به قابلیت object manager |
| 6 | `mt5/graphical_objects/lines.py` | مسئولیت محدود به قابلیت lines |
| 7 | `mt5/graphical_objects/channels.py` | مسئولیت محدود به قابلیت channels |
| 8 | `mt5/graphical_objects/fibonacci.py` | مسئولیت محدود به قابلیت fibonacci |
| 9 | `mt5/graphical_objects/gann.py` | مسئولیت محدود به قابلیت gann |
| 10 | `mt5/graphical_objects/elliott.py` | مسئولیت محدود به قابلیت elliott |

### Batch 07 — Dependency sequence 7

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `mt5/graphical_objects/shapes.py` | مسئولیت محدود به قابلیت shapes |
| 2 | `mt5/graphical_objects/arrows.py` | مسئولیت محدود به قابلیت arrows |
| 3 | `mt5/graphical_objects/labels.py` | مسئولیت محدود به قابلیت labels |
| 4 | `mt5/economic_calendar/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 5 | `mt5/economic_calendar/events.py` | Envelope و قرارداد رویداد |
| 6 | `mt5/economic_calendar/currencies.py` | مسئولیت محدود به قابلیت currencies |
| 7 | `mt5/economic_calendar/importance.py` | مسئولیت محدود به قابلیت importance |
| 8 | `mt5/account_info/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 9 | `mt5/account_info/account.py` | مسئولیت محدود به قابلیت account |
| 10 | `mt5/account_info/permissions.py` | مسئولیت محدود به قابلیت permissions |

### Batch 08 — Dependency sequence 8

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `mt5/account_info/margin.py` | مسئولیت محدود به قابلیت margin |
| 2 | `mt5/history/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 3 | `mt5/history/orders.py` | مسئولیت محدود به قابلیت orders |
| 4 | `mt5/history/deals.py` | مسئولیت محدود به قابلیت deals |
| 5 | `mt5/history/transactions.py` | مسئولیت محدود به قابلیت transactions |
| 6 | `mt5/terminal_bridge/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 7 | `mt5/terminal_bridge/bridge_client.py` | مسئولیت محدود به قابلیت bridge client |
| 8 | `mt5/terminal_bridge/event_receiver.py` | مسئولیت محدود به قابلیت event receiver |
| 9 | `mt5/terminal_bridge/chart_controller.py` | مسئولیت محدود به قابلیت chart controller |
| 10 | `mt5/terminal_bridge/indicator_controller.py` | مسئولیت محدود به قابلیت indicator controller |

### Batch 09 — Dependency sequence 9

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `mt5/terminal_bridge/object_controller.py` | مسئولیت محدود به قابلیت object controller |
| 2 | `mql5/Experts/MT5IntelligenceBridge.mq5` | نقطه ورود Expert Advisor |
| 3 | `mql5/Experts/Modules/TerminalEvents.mqh` | مسئولیت محدود به قابلیت TerminalEvents |
| 4 | `mql5/Experts/Modules/ChartToolsBridge.mqh` | مسئولیت محدود به قابلیت ChartToolsBridge |
| 5 | `mql5/Experts/Modules/IndicatorBridge.mqh` | مسئولیت محدود به قابلیت IndicatorBridge |
| 6 | `mql5/Experts/Modules/ObjectBridge.mqh` | مسئولیت محدود به قابلیت ObjectBridge |
| 7 | `mql5/Include/Bridge.mqh` | مسئولیت محدود به قابلیت Bridge |
| 8 | `mql5/Include/ChartObjects.mqh` | مسئولیت محدود به قابلیت ChartObjects |
| 9 | `mql5/Include/TerminalEvents.mqh` | مسئولیت محدود به قابلیت TerminalEvents |
| 10 | `mql5/Include/IndicatorBridge.mqh` | مسئولیت محدود به قابلیت IndicatorBridge |

### Batch 10 — Dependency sequence 10

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `mql5/Include/ObjectBridge.mqh` | مسئولیت محدود به قابلیت ObjectBridge |
| 2 | `mql5/Include/MarketDepthBridge.mqh` | مسئولیت محدود به قابلیت MarketDepthBridge |
| 3 | `analysis/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 4 | `analysis/common/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 5 | `analysis/common/atr.py` | مسئولیت محدود به قابلیت atr |
| 6 | `analysis/common/indicators.py` | مسئولیت محدود به قابلیت indicators |
| 7 | `analysis/swings/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 8 | `analysis/swings/pivots.py` | مسئولیت محدود به قابلیت pivots |
| 9 | `analysis/structure/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 10 | `analysis/structure/trend.py` | مسئولیت محدود به قابلیت trend |

### Batch 11 — Dependency sequence 11

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `analysis/structure/bos_choch.py` | مسئولیت محدود به قابلیت bos choch |
| 2 | `analysis/levels/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 3 | `analysis/levels/clustering.py` | مسئولیت محدود به قابلیت clustering |
| 4 | `analysis/levels/touches.py` | مسئولیت محدود به قابلیت touches |
| 5 | `analysis/levels/zones.py` | مسئولیت محدود به قابلیت zones |
| 6 | `analysis/levels/breakouts.py` | مسئولیت محدود به قابلیت breakouts |
| 7 | `analysis/levels/reference_levels.py` | مسئولیت محدود به قابلیت reference levels |
| 8 | `analysis/trendlines/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 9 | `analysis/trendlines/trendline.py` | مسئولیت محدود به قابلیت trendline |
| 10 | `analysis/trendlines/channel.py` | مسئولیت محدود به قابلیت channel |

### Batch 12 — Dependency sequence 12

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `analysis/liquidity/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 2 | `analysis/liquidity/equal_levels.py` | مسئولیت محدود به قابلیت equal levels |
| 3 | `analysis/liquidity/sweeps.py` | مسئولیت محدود به قابلیت sweeps |
| 4 | `analysis/order_blocks/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 5 | `analysis/order_blocks/detector.py` | مسئولیت محدود به قابلیت detector |
| 6 | `analysis/fair_value_gaps/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 7 | `analysis/fair_value_gaps/detector.py` | مسئولیت محدود به قابلیت detector |
| 8 | `analysis/momentum/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 9 | `analysis/momentum/candle_strength.py` | مسئولیت محدود به قابلیت candle strength |
| 10 | `analysis/multi_timeframe/__init__.py` | مرز بسته و API عمومی کنترل‌شده |

### Batch 13 — Dependency sequence 13

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `analysis/multi_timeframe/alignment.py` | مسئولیت محدود به قابلیت alignment |
| 2 | `analysis/regime/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 3 | `analysis/regime/detector.py` | مسئولیت محدود به قابلیت detector |
| 4 | `analysis/regime/tool_selector.py` | مسئولیت محدود به قابلیت tool selector |
| 5 | `analysis/evidence/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 6 | `analysis/evidence/registry.py` | مسئولیت محدود به قابلیت registry |
| 7 | `analysis/evidence/graph.py` | مسئولیت محدود به قابلیت graph |
| 8 | `analysis/evidence/provenance.py` | مسئولیت محدود به قابلیت provenance |
| 9 | `signals/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 10 | `signals/entry_paths.py` | مسئولیت محدود به قابلیت entry paths |

### Batch 14 — Dependency sequence 14

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `signals/scoring.py` | مسئولیت محدود به قابلیت scoring |
| 2 | `signals/late_entry.py` | مسئولیت محدود به قابلیت late entry |
| 3 | `signals/validation.py` | مسئولیت محدود به قابلیت validation |
| 4 | `signals/engine.py` | مسئولیت محدود به قابلیت engine |
| 5 | `signals/lifecycle.py` | مسئولیت محدود به قابلیت lifecycle |
| 6 | `signals/decision_trace.py` | مسئولیت محدود به قابلیت decision trace |
| 7 | `chart/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 8 | `chart/adapter.py` | مسئولیت محدود به قابلیت adapter |
| 9 | `chart/object_ids.py` | مسئولیت محدود به قابلیت object ids |
| 10 | `chart/layers.py` | مسئولیت محدود به قابلیت layers |

### Batch 15 — Dependency sequence 15

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `telegram/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 2 | `telegram/notifier.py` | مسئولیت محدود به قابلیت notifier |
| 3 | `telegram/formatter.py` | مسئولیت محدود به قابلیت formatter |
| 4 | `telegram/outbox.py` | مسئولیت محدود به قابلیت outbox |
| 5 | `telegram/reconciliation.py` | مسئولیت محدود به قابلیت reconciliation |
| 6 | `storage/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 7 | `storage/db.py` | مسئولیت محدود به قابلیت db |
| 8 | `storage/schema.sql` | ساختار پایگاه داده |
| 9 | `storage/repository.py` | مسئولیت محدود به قابلیت repository |
| 10 | `storage/checkpoints.py` | مسئولیت محدود به قابلیت checkpoints |

### Batch 16 — Dependency sequence 16

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `storage/integrity.py` | مسئولیت محدود به قابلیت integrity |
| 2 | `storage/migration_runner.py` | مسئولیت محدود به قابلیت migration runner |
| 3 | `storage/migrations/001_initial.sql` | مهاجرت اولیه پایگاه داده |
| 4 | `monitoring/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 5 | `monitoring/health.py` | مسئولیت محدود به قابلیت health |
| 6 | `monitoring/heartbeat.py` | مسئولیت محدود به قابلیت heartbeat |
| 7 | `monitoring/logging_setup.py` | مسئولیت محدود به قابلیت logging setup |
| 8 | `monitoring/metrics.py` | مسئولیت محدود به قابلیت metrics |
| 9 | `monitoring/alerting.py` | مسئولیت محدود به قابلیت alerting |
| 10 | `monitoring/watchdog.py` | مسئولیت محدود به قابلیت watchdog |

### Batch 17 — Dependency sequence 17

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `backtesting/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 2 | `backtesting/data_source.py` | مسئولیت محدود به قابلیت data source |
| 3 | `backtesting/replay.py` | مسئولیت محدود به قابلیت replay |
| 4 | `backtesting/costs.py` | مسئولیت محدود به قابلیت costs |
| 5 | `backtesting/walk_forward.py` | مسئولیت محدود به قابلیت walk forward |
| 6 | `backtesting/metrics.py` | مسئولیت محدود به قابلیت metrics |
| 7 | `backtesting/baseline_random.py` | مسئولیت محدود به قابلیت baseline random |
| 8 | `backtesting/report.py` | مسئولیت محدود به قابلیت report |

## Required supporting files before Batch 01

These are infrastructure/support files, not part of the 10 production-file count:

- `pyproject.toml` — project metadata, Python constraint, dependencies, Ruff, pytest, mypy/pyright configuration.
- `.gitignore` — Python, IDE, MT5 local data, secrets, generated artifacts.
- `.env.example` — variable names only; no real credentials.
- `.github/workflows/ci.yml` — lint, type checks, tests, dependency rules, secret scan.
- `tests/__init__.py`
- `tests/conftest.py`
- `tests/contracts/__init__.py`
- `tests/contracts/test_contract_conformance.py`
- `tests/contracts/test_event_contracts.py`
- `tests/core/test_errors.py`
- `tests/core/test_status.py`
- `tests/core/test_events.py`
- `tests/core/test_bus.py`
- `tests/core/test_dispatcher.py`
- `tests/mt5/test_connection.py`
- `tests/mt5/test_reconnect.py`

If the current README does not yet list a support path above, add it to the tree before creating it. The tests must be written with the corresponding production behavior, not postponed until the end.

## Mandatory per-file header

Every Python production file must contain:

```python
"""
Project: MetaTrader-5.1
Module: <fully-qualified-module>
Module-Version: 0.1.0
Author: hasanzadeh
Python: 3.11.x (project constraint is authoritative)

Responsibility:
    <one bounded responsibility>

Public API:
    <explicit public symbols>

Allowed Dependencies:
    <exact public modules/contracts>

Forbidden Dependencies:
    <explicit prohibited modules>

Side Effects:
    <none, or precisely described>

Failure Semantics:
    <typed errors/status and recovery ownership>

Tests:
    <test paths>
"""
```

For MQL5, use a block comment with the same metadata fields and the protocol/compiler version. SQL files use leading SQL comments. The project version is authoritative; do not allow per-file version drift.

## Acceptance state

Every listed path is **planned**, not implemented. A file changes to **implemented** only when non-placeholder code exists; to **tested** only when its focused tests and relevant suite pass; to **verified** only when CI, dependency checks, contract tests and review evidence are attached; and to **merged** only after the PR is merged and the post-merge main commit is checked.

## Per-file dependency inheritance

The path's nearest owning package determines its default dependency policy. This is binding for every file listed above; an exception must be recorded explicitly in the manifest and approved before implementation.

| File path prefix | Allowed dependencies | Forbidden dependencies |
|---|---|---|
| `core/**` | Python standard library; other `core` public modules only where needed | All domain packages, MT5 SDK, network, database, Telegram, chart, scripts, tests |
| `mt5/**` | Python standard library, `core` public contracts, official MetaTrader5 adapter dependency, own package public/internal modules | `analysis`, `signals`, `storage` internals, `telegram`, scripts, tests |
| `analysis/**` | Python standard library, `core` contracts, own analysis public APIs | MT5 SDK/adapters, network, filesystem persistence, database, Telegram, chart, signals |
| `signals/**` | `core` contracts, documented `analysis` and `analysis.evidence` public APIs, own package | MT5 adapters, storage implementation, Telegram transport, chart rendering |
| `chart/**` | `core` contracts, signal/analysis output DTOs, MT5 public chart/object adapter contracts | MT5 private internals, analysis algorithms, signal decisions, storage internals, Telegram |
| `telegram/**` | `core` contracts, notification DTOs, approved signal presentation DTOs, Telegram SDK | MT5, analysis internals, signal engine internals, chart internals, storage internals |
| `storage/**` | `core` persistence contracts, standard library, selected database driver, own package | Domain decision engines, MT5 SDK, Telegram, chart, monitoring internals |
| `monitoring/**` | `core` status/event contracts, standard library, metrics/logging dependencies, notification request contract | Service lifecycle ownership, direct Telegram delivery, domain decision internals |
| `backtesting/**` | `core` contracts, market-data public contracts, analysis/signal public APIs through explicit adapters, own package | Live MT5 connection ownership, Telegram delivery, hidden duplicate live business rules |
| `mql5/**` | MQL5 standard library and approved bridge protocol declarations/includes | Python implementation, Python package internals, undocumented wire fields |
| `scripts/**` | Public APIs of modules, config loading and composition dependencies | Private domain implementation imports; business logic ownership |
| `tests/**` | Public APIs and explicitly targeted internals of the unit under test; test utilities | Imports from production into tests; test-to-test hidden runtime coupling |

For individual files, the exact allowed dependencies must be narrowed further in that file's mandatory header. The table above is an upper bound, not a blanket import permission. No file may import an entire peer package when a narrower public symbol or protocol suffices.

## File inventory integrity

The inventory above contains 168 planned production files derived from the README tree at planning time. The ten-file allocation tables repeat Batch 01 once for clarity; this does not increase the inventory count. Test/configuration/documentation files are tracked separately and do not count as production files. Any README tree change must be reconciled against this manifest before implementation proceeds.
