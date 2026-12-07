# MetaTrader-5.1 Architecture

**Status:** Proposed normative architecture baseline  
**Applies to:** All Python, MQL5, scripts, tests, configuration, and documentation in this repository  
**Change policy:** No file, module, feature, or responsibility may be removed, merged, or relocated without explicit project-owner approval.

## 1. Architectural objective

The system is a modular, single-responsibility, contract-driven architecture with deliberately low coupling. Each module owns one bounded capability, performs that capability, publishes its result or status, and consumes other capabilities only through explicit public contracts.

The goal is not zero communication. The goal is controlled communication without shared implementation ownership.

## 2. Non-negotiable principles

1. **Preserve capabilities:** a refactor must not silently remove, weaken, bypass, or replace an existing capability.
2. **No unauthorized deletion or merging:** deleting, merging, renaming, or relocating a file/module requires explicit approval from the project owner. Apparent overlap is a reason to clarify boundaries, not to delete code.
3. **Single responsibility:** each module has one primary responsibility and one accountable owner.
4. **Single source of truth:** each business fact, state transition, and operation has one authoritative owner. Other modules may consume, project, cache, display, or report it, but must not independently redefine it.
5. **Low coupling:** depend on stable contracts and narrow public interfaces, not another module's internal classes, data structures, or storage.
6. **High cohesion:** code that changes for the same responsibility belongs together; unrelated responsibilities do not.
7. **Explicit communication:** use typed request/response contracts for direct queries and versioned events for notifications or asynchronous facts.
8. **Observable operation:** modules publish structured outcomes, health, correlation identifiers, and actionable errors without leaking secrets.
9. **Independent verification:** each module has focused unit/contract tests; cross-module behavior is tested at integration boundaries.
10. **Incremental delivery:** architecture does not authorize implementing all capabilities in one phase. The approved roadmap and phase gates remain authoritative.

## 3. Module boundary model

A module boundary consists of:
- purpose and non-goals;
- accountable owner;
- public input contract;
- public output contract;
- events consumed and emitted;
- state owned and state explicitly not owned;
- permitted dependencies;
- failure and recovery behavior;
- security and observability obligations;
- unit, contract, integration, and regression tests;
- acceptance criteria and traceability to approved requirements/decisions.

A module's public API is the only supported code-level entry point. Internal implementation details are private even if Python technically allows importing them.

## 4. Responsibility versus collaboration

Two modules may participate in the same end-to-end feature without overlapping ownership.

Examples:
- `mt5.graphical_objects` owns the lifecycle and execution of native MT5 chart objects. `chart` owns mapping analytical/display intent to presentation layers and stable display identifiers. The chart layer requests object operations through a narrow adapter/contract; it does not reimplement MT5 object operations.
- `mt5.chart_tools` owns native chart configuration, templates, profiles, and chart properties. `chart` owns analytical presentation composition. Neither becomes the other's owner.
- `mt5.indicators` owns invocation and lifecycle of MT5 indicator handles and native indicator values. `analysis.common` owns terminal-independent analytical calculations. Shared mathematical definitions must be specified once in a suitable contract/specification and implementations must have conformance tests; neither package may secretly call the other's internals.
- `core.events` owns the canonical event envelope and common event metadata. `mt5.terminal.terminal_events` owns translation of terminal-specific observations into canonical events. It does not define a competing global event envelope.
- `signals.lifecycle` owns signal state transitions. `storage.checkpoints` owns durable checkpoint persistence and recovery mechanics. Storage persists lifecycle snapshots; it does not decide signal transitions.
- `monitoring.alerting` owns alert policy and alert state. `telegram.notifier` owns delivery through Telegram. Monitoring requests delivery through a notification contract; Telegram does not decide whether a system condition is an alert.
- `mt5.market_data.timeframes` owns MT5 data retrieval timeframe identifiers/mapping. `mt5.chart_tools.timeframes` owns chart UI timeframe operations. Both use a shared canonical timeframe contract where needed; they do not duplicate conversion policy.

## 5. Communication model

### 5.1 Request/response
Use a narrow, typed public interface when a caller needs a result before proceeding. The caller depends on a protocol/contract, not the concrete implementation. The provider owns validation and semantics of its response.

### 5.2 Events
Use events to announce a fact that has occurred or a state change. Events are immutable messages with a versioned schema. The producer owns the meaning and correctness of the fact; the bus transports it; consumers decide their own reaction.

### 5.3 Bus and dispatcher
- `core.events`: canonical event envelope, metadata, and compatibility rules.
- `core.bus`: transport/subscription mechanics only.
- `core.dispatcher`: routing and handler invocation only.
- None of these components may contain market, signal, chart, storage, or Telegram business rules.
- A module must not bypass the bus/contract boundary by importing another module's private event handler.

### 5.4 Reporting
Every module reports operation outcomes through a common result/status contract and emits relevant lifecycle events. Reporting is not permission to mutate another module's state.

## 6. State ownership

Each stateful concept has one owner:
- MT5 connection state: `mt5.connection`.
- terminal facts/state projection: `mt5.terminal`.
- broker symbol metadata and discovery: `mt5.symbol_metadata`.
- normalized market-data validity and retrieval results: `mt5.market_data`.
- analysis findings and evidence provenance: `analysis` submodules and `analysis.evidence` within their bounded responsibilities.
- signal decision and lifecycle: `signals`.
- native MT5 chart-object state: `mt5.graphical_objects`.
- presentation layer composition: `chart`.
- Telegram delivery/outbox state: `telegram`.
- durable storage mechanics, schema, migrations, integrity and checkpoints: `storage`.
- operational health and metrics: `monitoring`.

Persistence does not transfer domain ownership to storage. Storage is the durable mechanism; the owning domain defines the meaning and valid transitions of its data.

## 7. Composition and runtime orchestration

Entry points (`scripts/run_live.py` and `scripts/run_backtest.py`) are composition roots: they assemble implementations, configuration, adapters, and runtime lifecycle. They may wire modules together but must not become alternative owners of domain logic.

If orchestration grows beyond a small composition responsibility, propose a dedicated orchestration module through an architecture decision before adding it. Do not hide orchestration in unrelated modules.

## 8. MQL5/Python boundary

- `mql5/Include` contains reusable MQL5-side protocol/library declarations and helpers.
- `mql5/Experts/MT5IntelligenceBridge.mq5` is the Expert Advisor entry point.
- `mql5/Experts/Modules` contains bounded EA-side bridge adapters/event producers.
- `mt5/terminal_bridge` owns Python-side bridge transport, reception, and concrete command/event adapters.
- `mt5.chart_context` declares the chart-context port at its own public boundary; its consumers depend on that port, never on a future concrete transport.
- `mt5.graphical_objects` declares/implements the native-object adapter boundary; it must not import `chart` analysis or presentation internals.
- `docs/BRIDGE_PROTOCOL.md` is the authoritative versioned logical message contract. A separate owner-approved transport ADR must settle transport, framing, peer authentication, key handling, endpoint lifecycle, and Windows terminal configuration before transport code is implemented.
- Python and MQL5 implementations must conform to the same versioned message schemas and compatibility rules. Neither side may invent private incompatible fields.

## 9. Architecture change control

Before adding or changing a module boundary:
1. identify the requirement or approved decision;
2. state why the existing owner cannot safely own the responsibility;
3. define the proposed single responsibility and non-goals;
4. map inputs, outputs, events, state, and dependencies;
5. assess existing consumers and feature preservation;
6. update the responsibility matrix and dependency rules;
7. add/update contract and regression tests;
8. document migration and compatibility behavior;
9. obtain required approval before destructive or structural changes.

A directory tree is a plan, not proof that code exists or is complete. A module is accepted only when implementation, contracts, tests, evidence, and phase authorization are verified.


## 10. Chart-native technical analyst

The product includes a visible, chart-operating technical analyst. It is not limited to returning BUY/SELL text or calculating indicators. Its accepted analysis is rendered as inspectable native MetaTrader chart objects.

### 10.1 Required observable behavior

- Identify and label confirmed/provisional swing highs and lows.
- Determine market structure and direction; draw trendlines/channels with anchor evidence.
- Identify support/resistance as price zones or levels, with touch/rejection/break evidence.
- Mark BOS/CHoCH and distinguish wick penetration from confirmed close-based breaks according to explicit rule configuration.
- Assess trend strength and weakness using documented measurable evidence, including structure continuity, impulse/pullback behavior, momentum and volatility context. Classification must expose reasons and uncertainty; it must not claim certainty.
- Draw candidate entry areas, invalidation/stop levels, staged targets and exit annotations only when the scenario rules and risk constraints are satisfied.
- Display labels that explain the object, timeframe, state (provisional/confirmed/invalidated), and evidence reference.
- Reconcile objects after new bars, tick updates, symbol/timeframe switches, chart reloads and reconnection without uncontrolled duplication.

### 10.2 Ownership boundaries

- `mt5.chart_context`: active chart identity, symbol, timeframe, visible range, immutable chart snapshots, same-terminal supplementary timeframe contexts and chart lifecycle events. It declares a narrow injectable `ChartContextPort`; concrete acquisition adapters are supplied through dependency injection. It acquires context; it does not interpret price action.
- `analysis`: pure analysis of supplied snapshots. It owns swings, structure, levels, trendlines, liquidity, imbalance, momentum, regime, trend strength/weakness and evidence. It does not import MT5 or draw.
- `analysis.entry_exit`: candidate setup, invalidation and target calculations. It does not execute orders.
- `signals`: combines validated analysis outputs into signal/risk/exit lifecycle decisions. Signal output is not an order-placement command.
- `contracts.drawing_port`: canonical neutral owner of immutable drawing DTOs, lifecycle requests/results, typed errors and the `DrawingPort` Protocol. It imports only Python standard-library types and owns no business decisions or native execution.
- `chart`: converts accepted analysis/decision DTOs into a deterministic drawing plan, stable IDs, annotation lifecycle and reconciliation intent. It consumes the injected `DrawingPort`; it must not import `mt5`.
- `mt5.graphical_objects`: native graphical object lifecycle (create/update/delete/readback) and native-property adaptation. It implements the same `DrawingPort` contract and must not import `chart`.
- `mt5.chart_tools`: chart-level controls, display properties, templates and profiles.
- `mql5` and `mt5.terminal_bridge`: versioned terminal-side bridge only for operations that cannot be safely or reliably performed through the official Python package. `mt5.chart_context` and `mt5.graphical_objects` must remain independently testable against their declared ports before the concrete transport batch exists. No undocumented wire messages.

### 10.3 Drawing integrity and auditability

Every drawing command must include a stable object key, chart ID, symbol, timeframe, object type, coordinates, style, lifecycle state, source-analysis/evidence ID, creation/update reason and schema version. Re-running the same drawing plan must be idempotent. Updates must be scoped to objects owned by this application; user-created chart objects must never be deleted or overwritten. Historical confirmed annotations must not be backdated or silently rewritten. Live-bar/provisional annotations must be visually distinguishable and may be revised only under explicit lifecycle rules.

### 10.4 Source-of-truth and data constraints

Live technical analysis consumes the selected MT5 chart as the primary visual context and, for multi-timeframe analysis, additional symbol/timeframe contexts requested from the same connected MT5 terminal. Every context retains its own chart/source identity, symbol, timeframe and time range. External market-price APIs, websites, REST feeds and third-party quote services are prohibited for live analysis unless an explicit owner-approved ADR changes this rule. Analysis is deterministic over its supplied snapshot and must record source, symbol, timeframe, bar range, timestamp and completeness. Economic calendar is a separate optional context, not a substitute market-price feed. Historical backtesting must declare whether data comes from recorded chart/terminal history or an explicitly approved dataset; it must never silently mix live and external sources.

### 10.5 Non-goals and safety boundaries

The visual analyst does not imply autonomous order execution. Drawing an entry, stop or target is an analytical annotation only. Execution requires a separately approved trading/execution capability, risk controls and explicit authorization. A chart annotation is not a guarantee of future price behavior.


## 11. Bridge dependency sequencing

The Python chart-context and native-object packages may be implemented against complete, typed ports and deterministic fake adapters before the concrete MQL5 transport exists. The consumer-facing drawing contract is canonically owned by `contracts.drawing_port`; `chart` and `mt5.graphical_objects` depend inward on it, and only the composition root wires the concrete adapter into the chart-facing consumer. This is not permission to ship a fake runtime adapter or claim live chart functionality. The concrete Bridge batch must later provide conforming adapters and Windows integration evidence. No package may import a not-yet-built implementation module; dependency injection is the only allowed forward integration point. The transport ADR and `BRIDGE_PROTOCOL.md` conformance suite are mandatory prerequisites for implementing the concrete Bridge transport.


## 12.6 Approved Drawing Port decision — Option B

**Decision ID:** `ARCH-FIX-001`  
**Decision status:** OPTION B APPROVED BY PROJECT OWNER; CONTRACT BASELINE IMPLEMENTED; ADAPTER/INTEGRATION EVIDENCE OPEN  
**Canonical contract owner:** `contracts.drawing_port`

The owner selected **Option B — neutral shared contract package**.

- `chart` imports the public DTOs and `DrawingPort` Protocol from `contracts.drawing_port`; it never imports `mt5`.
- `mt5.graphical_objects` imports and implements the same contract; it never imports `chart`.
- The composition root alone imports/wires both sides and injects the concrete adapter into the chart-facing consumer.
- `contracts.drawing_port` imports only standard-library types. It must not import `chart`, `mt5`, analysis, signals, transport, or I/O.

### Canonical API

`contracts/drawing_port.py` defines immutable chart scope, coordinates, style, object specification/readback, lifecycle, create/update/delete/readback requests, result/status and error DTOs, plus the structural `DrawingPort` Protocol. This contract-only Stage 0 artifact is not a production adapter, does not count as an accepted production Batch, and does not change the 189-file/19-Batch manifest. The `chart` and `mt5.graphical_objects` packages are absent from the current tree; their integration belongs in their planned batches, not in placeholder code.

### Required semantics

1. **Stable identity:** `(chart_id, symbol, timeframe, owner_namespace, object_key)`; keys remain stable across redraws.
2. **Ownership isolation:** mutations are scoped to the application namespace. User-created and foreign objects must never be overwritten or deleted. Unknown ownership is not permission to mutate.
3. **Lifecycle:** create/update/delete/readback are distinct. Update of a missing object returns `NOT_FOUND`, never implicit create. Deleting an already absent application-owned object is idempotent success. Readback of an absent object returns `NOT_FOUND`.
4. **Idempotency:** mutations require an idempotency key. Same key + same request returns the same logical outcome; same key + different request returns `CONFLICT`. Each adapter documents and tests its retention window.
5. **Concurrency:** update requires an expected revision; delete may use one. Stale revisions return `CONFLICT`.
6. **Failure:** typed statuses are `SUCCESS`, `NOT_FOUND`, `CONFLICT`, `INVALID_REQUEST`, `UNAVAILABLE`, `FAILED`. Missing adapter fails closed as `UNAVAILABLE`; no fake-success fallback.
7. **Traceability:** each object carries schema version, source evidence ID, lifecycle state and change reason. Readback carries revision and timestamps.
8. **Neutrality:** coordinates are time/price or pixel pairs; style vocabulary is vendor-neutral. Native MT5 property names/types remain adapter-private.
9. **Compatibility:** schema changes require an explicit compatibility decision and contract tests.

### Verification and remaining acceptance conditions

- Static checks allow `chart -> contracts` and `mt5.graphical_objects -> contracts`, while rejecting `chart -> mt5`, `mt5.graphical_objects -> chart`, and `contracts -> product modules/I/O`.
- Contract tests cover immutable DTOs, valid/invalid coordinates, identity/evidence, idempotency-key presence and typed failures.
- Adapter contract/integration tests must prove revision conflicts, idempotent retries, scoped deletion, preservation of user objects, readback consistency and fail-closed unavailable behavior.
- Real Windows MT5 terminal tests must verify native create/update/delete/readback and user-object preservation. A fake adapter or wheel import is not native-runtime evidence.

**Current ARCH-FIX-001 state:** decision approved; neutral contract/static tests passed on exact candidate SHA `9428571cef0d8c852661c461c50581c0b7f2afbc` (CI run `47859642580`, all three jobs successful, 48 tests passed). The finding remains **IN_PROGRESS** until planned adapter, DI, integration and native-terminal evidence are complete.
