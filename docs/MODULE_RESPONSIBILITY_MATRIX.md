# Module Responsibility Matrix

**Status:** Proposed normative ownership register  
**Rule:** Every responsibility has one accountable owner. Collaboration is allowed; duplicate authority is not. No listed file or capability may be deleted, merged, renamed, or moved without explicit project-owner approval.

## 1. Ownership rules

- The owner listed below is accountable for the meaning, validation, and lifecycle of the capability.
- Consumers may request work, subscribe to events, persist snapshots, display projections, or report health; they may not redefine the owner's rules.
- Public APIs and contracts are the supported integration surface. Private implementation imports are prohibited.
- A module may contain multiple files only when those files support the same bounded responsibility.
- Where the matrix says "shared contract", the contract defines the common vocabulary; it does not create multiple owners of business behavior.
- If a responsibility cannot be assigned unambiguously, implementation is blocked until an Architecture Decision Record (ADR) assigns ownership.

## 2. Root and cross-cutting modules

| Path | Sole primary responsibility | Owns | Explicitly does not own |
|---|---|---|---|
| `core/contracts.py` | Shared foundational type and interface contracts | Stable core DTOs/protocols | Domain decisions or concrete adapters |
| `contracts.drawing_port` | Canonical neutral Drawing Port contract | Drawing DTOs, lifecycle requests/results, typed errors and DrawingPort Protocol | Native MT5 execution, chart planning, transport, I/O or business decisions |
| `core/errors.py` | Common error taxonomy | Error categories and safe metadata shape | Recovery policy of individual modules |
| `core/status.py` | Common operation status vocabulary | Status definitions and mapping contract | Domain lifecycle transitions |
| `core/events.py` | Canonical event envelope | Event metadata, version and envelope rules | Terminal-specific event detection or transport |
| `core/bus.py` | Event transport | Publish/subscribe mechanics | Routing policy or business logic |
| `core/dispatcher.py` | Event dispatch | Route events to registered handlers | Event transport implementation or business logic |
| `scripts/probe_*.py` | Read-only diagnostic entry points | Probe execution and evidence output | Production domain ownership |
| `scripts/run_live.py` | Live composition root | Wiring and runtime startup/shutdown | Market analysis, signal decisions, storage rules |
| `scripts/run_backtest.py` | Backtest composition root | Wiring replay and evaluation components | Strategy semantics or metric definitions |
| `config/` | Declarative runtime configuration | Defaults and operator-supplied settings | Runtime state or hidden business logic |

## 3. MT5 integration modules

| Path | Sole primary responsibility | Owns | Explicitly does not own |
|---|---|---|---|
| `mt5.connection` | MT5 connection lifecycle | Connect/disconnect, connection retry/reconnect policy | Terminal facts, market-data validation |
| `mt5.terminal` | Terminal facts and state observation | Terminal info/state and translation of terminal observations | Connection establishment or global event envelope |
| `mt5.symbol_metadata` | Broker symbol identity and metadata discovery | Broker symbol descriptors and discovery | Canonical cross-system identity policy unless defined by shared contract |
| `mt5.market_data` | Market-data retrieval and validation | Candle/tick retrieval, data validity, retrieval lookback, MT5 timeframe mapping and data-time utilities | Analysis interpretation, chart UI configuration |
| `mt5.market_watch` | Market Watch observations | Watchlist symbols, quotes, market statistics and tick-chart source data | Canonical historical data validation or analytical signals |
| `mt5.market_depth` | Market depth acquisition and representation | Subscription, order-book snapshots and depth events | Trade execution or inferred liquidity analysis |
| `mt5.indicators` | Native MT5 indicator execution | Built-in/custom indicator invocation, handles and returned native values | Terminal-independent analysis calculations |
| `mt5.chart_tools` | Native chart configuration | Chart lifecycle/configuration, properties, templates, profiles and chart UI timeframe operations | Analytical presentation composition or object lifecycle internals |
| `mt5.graphical_objects` | Native MT5 graphical object lifecycle | Create/update/delete native objects and object-specific geometry operations | Deciding what analysis should be displayed |
| `mt5.economic_calendar` | MT5 economic-calendar data access and normalization | Calendar events, currency association and importance classification | Strategy decisions based on events |
| `mt5.account_info` | Account facts and permissions observation | Account snapshot, permission facts and margin facts | Credentials management, order execution, risk decision policy |
| `mt5.history` | Broker trade-history retrieval | Historical orders, deals and transactions from MT5 | Backtest trade simulation or signal lifecycle |
| `mt5.terminal_bridge` | Python-side bridge transport/adapters | Bridge client, inbound event reception and chart/indicator/object command adapters | MQL5 business logic or Python domain decisions |

## 4. MQL5 modules

| Path | Sole primary responsibility | Owns | Explicitly does not own |
|---|---|---|---|
| `mql5/Experts/MT5IntelligenceBridge.mq5` | EA entry point and lifecycle composition | EA initialization, event loop and shutdown wiring | Python-side orchestration or domain analysis |
| `mql5/Experts/Modules/TerminalEvents.mqh` | Terminal event capture on EA side | Capture and adaptation of MQL5 terminal callbacks | Canonical cross-platform event envelope definition |
| `mql5/Experts/Modules/ChartToolsBridge.mqh` | EA-side chart command adapter | Apply chart configuration commands | Python chart presentation policy |
| `mql5/Experts/Modules/IndicatorBridge.mqh` | EA-side indicator command adapter | Execute/return indicator bridge operations | Analysis algorithms |
| `mql5/Experts/Modules/ObjectBridge.mqh` | EA-side graphical object command adapter | Execute native object commands | Decide analytical objects or signal meaning |
| `mql5/Include/Bridge.mqh` | Reusable MQL5 bridge protocol primitives | Shared serialization/transport helpers | EA orchestration |
| `mql5/Include/ChartObjects.mqh` | Reusable MQL5 chart-object primitives | Low-level object helper functions | Object ownership policy in Python |
| `mql5/Include/TerminalEvents.mqh` | Reusable MQL5 terminal-event declarations/helpers | MQL5 event-side shared primitives | Canonical Python event schema |
| `mql5/Include/IndicatorBridge.mqh` | Reusable MQL5 indicator bridge primitives | Indicator-side shared helpers | Indicator analysis semantics |
| `mql5/Include/ObjectBridge.mqh` | Reusable MQL5 object bridge primitives | Object-side shared helpers | Presentation composition |
| `mql5/Include/MarketDepthBridge.mqh` | Reusable MQL5 market-depth bridge primitives | Depth-side shared helpers | Python order-book interpretation |

## 5. Analysis and decision modules

| Path | Sole primary responsibility | Owns | Explicitly does not own |
|---|---|---|---|
| `analysis.common` | Terminal-independent shared calculations | Reusable mathematical/indicator calculations | MT5 indicator handle lifecycle |
| `analysis.swings` | Swing/pivot detection | Pivot rules and swing outputs | Trend/structure classification |
| `analysis.structure` | Market-structure interpretation | Trend, BOS and CHOCH classification | Raw candle retrieval |
| `analysis.levels` | Price-level and zone analysis | Clustering, touches, zones, breakouts and reference levels | Signal scoring or chart object execution |
| `analysis.trendlines` | Trendline/channel analysis | Trendline and channel calculations | Native chart rendering |
| `analysis.liquidity` | Analytical liquidity-pattern detection | Equal levels and sweep findings | Broker order-book acquisition |
| `analysis.order_blocks` | Order-block detection | OB detection rules and findings | Signal lifecycle |
| `analysis.fair_value_gaps` | FVG detection | FVG detection rules and findings | Signal scoring |
| `analysis.momentum` | Candle/momentum strength analysis | Momentum measurements | Global regime classification |
| `analysis.multi_timeframe` | Cross-timeframe analytical alignment | Alignment result and evidence | MT5 chart timeframe control |
| `analysis.regime` | Market regime classification and analytical tool selection | Regime result and analysis-tool selection | Signal execution or MT5 indicator handle management |
| `analysis.evidence` | Evidence identity, graph and provenance | Evidence registration, relationships and source/time lineage | Creating the underlying analytical finding or final signal decision |
| `signals` | Signal decision and lifecycle | Entry paths, scoring, late-entry rules, validation, decision engine, lifecycle and decision trace | Raw market-data retrieval, chart rendering or message delivery |

## 6. Output, persistence, observability and evaluation modules

| Path | Sole primary responsibility | Owns | Explicitly does not own |
|---|---|---|---|
| `chart` | Analytical presentation composition | Mapping approved analytical/signal output to display layers and stable display IDs | Native MT5 object execution or analysis decisions |
| `telegram` | Telegram delivery lifecycle | Formatting, sending, outbox, delivery reconciliation | Alert policy or signal generation |
| `storage` | Durable persistence infrastructure | DB connection, schema, repositories, migrations, integrity checks and checkpoint storage/recovery mechanics | Domain state-transition decisions |
| `monitoring` | Operational observability and alert policy | Health, heartbeat, structured logging setup, metrics, alert evaluation and watchdog | Owning the monitored service's lifecycle or Telegram transport |
| `backtesting` | Historical simulation and evaluation | Data source adapter, replay, transaction costs, walk-forward, metrics, random baseline and reports | Live MT5 connection lifecycle or production signal-state ownership |

## 7. Test ownership

| Test path | Responsibility |
|---|---|
| `tests/fixtures` | Reusable deterministic test data only |
| `tests/scenarios` | Named market/connection scenarios only |
| `tests/mt5` | MT5 adapter/module behavior |
| `tests/mql5` | Bridge protocol and MQL5/Python boundary behavior |
| `tests/contracts` | Contract schema, compatibility and conformance |
| `tests/analysis` | Analysis algorithms and evidence |
| `tests/signals` | Signal decisions and lifecycle |
| `tests/chart` | Presentation mapping and object identity |
| `tests/telegram` | Message formatting, delivery and reconciliation |
| `tests/storage` | Persistence, migrations, integrity and checkpoint mechanics |
| `tests/monitoring` | Health, metrics, alert policy and watchdog behavior |
| `tests/backtesting` | Replay, costs, walk-forward and metric correctness |
| `tests/integration` | Explicitly named cross-module workflows and boundary behavior |
| `tests/regression` | Previously confirmed defects and feature-preservation guarantees |
| `tests/property` | Invariants over broad generated input spaces |

Test files verify production ownership; they do not become alternative production implementations.

## 8. Potentially similar names: required boundary distinctions

| Concern | Authoritative owner | Collaborating module | Boundary |
|---|---|---|---|
| Event envelope vs terminal event detection | `core.events` | `mt5.terminal.terminal_events` | Core defines envelope; MT5 adapter detects/translates facts |
| Bus vs dispatcher | `core.bus` for transport; `core.dispatcher` for routing | Event producers/consumers | Transport and routing are separate technical responsibilities |
| Data timeframe vs chart timeframe | `mt5.market_data.timeframes` for retrieval | `mt5.chart_tools.timeframes` for UI | Shared canonical timeframe vocabulary; distinct operations |
| Native indicators vs analytical calculations | `mt5.indicators` for MT5 execution | `analysis.common` for independent math | Different execution environments; conformance where semantics match |
| Native objects vs chart presentation | `mt5.graphical_objects` for object lifecycle | `chart` for presentation mapping | Intent versus native execution |
| Signal lifecycle vs checkpoint persistence | `signals.lifecycle` for transitions | `storage.checkpoints` for persistence | Domain state machine versus durable storage |
| Alert policy vs Telegram delivery | `monitoring.alerting` for alert decisions | `telegram.notifier` for delivery | Alert decision versus transport |

## 9. Matrix maintenance

Every new module/file must be added to this matrix before implementation. Every change of ownership requires an ADR and explicit approval. A code review must reject:
- two modules writing the same authoritative state;
- duplicated business rules without a documented conformance strategy;
- a consumer bypassing the owner's public API;
- undocumented dependencies;
- a module whose responsibility cannot be stated in one clear sentence.


## 10. Chart-native analyst ownership

| Path | Sole primary responsibility | Owns | Explicitly does not own |
|---|---|---|---|
| `mt5/chart_context` | Acquire selected chart context through an injected port | Chart identity, symbol/timeframe, visible range, snapshots, chart lifecycle events and public `ChartContextPort` | Price-action interpretation, signal decisions, drawing plans and concrete transport ownership |
| `analysis/trend_strength` | Assess trend strength/weakness | Measurable evidence and explainable classification | MT5 access, drawing, order execution |
| `analysis/entry_exit` | Produce analytical scenario levels | Candidate entry, invalidation, stop reference and targets | Signal lifecycle, order placement |
| `signals/risk_levels.py` | Aggregate risk levels for a validated signal | Signal-scoped stop/risk references | Native chart rendering or order execution |
| `signals/exit_paths.py` | Manage signal exit-path state | Partial/full exit conditions and lifecycle outputs | MT5 object operations or execution |
| `chart/drawing_plan.py` | Build deterministic drawing plan | Mapping of approved analysis outputs to typed draw commands | Market analysis or native object calls |
| `chart/drawing_executor.py` | Coordinate drawing-port execution | Ordered application of drawing commands and result collection | Native MT5 implementation details or analysis |
| `chart/annotation_manager.py` | Manage explanatory annotations | Annotation lifecycle and evidence labels | Authoritative analysis decisions |
| `chart/chart_reconciliation.py` | Reconcile desired vs owned chart objects | Idempotent update/delete plan and drift reporting | Deleting user-owned objects |
| `chart/object_ids.py` | Define and validate the application object-ID namespace and syntax | Namespace constants, format version, parsing and validation | Identity derivation, market semantics or native object execution |
| `chart/object_identity.py` | Derive deterministic drawing identities from typed scope/evidence inputs | Canonical identity tuple and deterministic key derivation | Namespace policy ownership, market semantics or native object execution |
| `mt5.graphical_objects` | Adapt native chart-object lifecycle behind a typed port | Create/update/read/delete requests and readback for app-owned objects; public object-operation port | Analysis decisions, signal policy, chart presentation composition and transport protocol ownership |
| `mt5.chart_tools` | Control chart presentation | Chart properties, templates and profiles | Technical interpretation |

### 10.1 Analysis-to-chart responsibility chain

`mt5.chart_context` provides immutable chart context -> `analysis` produces typed findings and evidence -> `signals` validates signal/risk lifecycle where applicable -> `chart` builds a stable drawing plan -> `mt5.graphical_objects` executes native chart operations. The chain is one-way. A rendering failure must not mutate or invalidate the underlying analysis result.

Every new file above must receive the mandatory per-file header and focused tests before its batch is accepted.


## 11. Object identity split (mandatory)

`chart/object_ids.py` owns namespace and syntax only: prefix, supported identity-format version, parsing, and validation. `chart/object_identity.py` owns deterministic derivation from typed inputs (application namespace, terminal/chart scope, symbol, timeframe, analytical finding/evidence identity, and object role). It consumes the format contract but must not redefine its constants. Both files are retained because their responsibilities are distinct; neither may be deleted or merged based on name similarity. Acceptance tests must prove deterministic output, namespace isolation, version parsing, collision-resistant input composition, and rejection of malformed identifiers.

## 12. Port-first integration rule

`mt5.chart_context` defines its own acquisition port and DTOs; `mt5.graphical_objects` defines its own native-object operation port and DTOs. Concrete implementations are injected by the composition root. The modules may be unit/contract tested with deterministic fakes, but fake adapters are test-only and cannot be registered as live production adapters. The later `mt5.terminal_bridge` implementation must conform to these ports without introducing reverse imports or changing their semantics.
