# Dependency and Communication Rules

**Status:** Proposed normative engineering rules  
**Enforcement target:** Python imports, MQL5 includes, runtime wiring, event contracts, tests, and CI  
**Change policy:** No destructive refactor or ownership transfer without explicit project-owner approval.

## 1. Dependency principles

1. Depend on abstractions/contracts, not concrete peer-module internals.
2. A module may import its own internal files. Cross-module imports must use the provider's documented public API or a stable contract.
3. No circular imports or cyclic package-level dependency paths.
4. No hidden dependency through global mutable state, singleton registries, direct database access, filesystem conventions, or environment reads.
5. A consumer must not read or write another module's private storage/tables.
6. Domain modules must not depend on transport or presentation details.
7. Infrastructure adapters may depend on contracts and implement ports; domain policy must not depend on a specific adapter.
8. The composition root wires implementations. It does not move business rules into scripts.
9. Prefer the narrowest dependency that supports the use case. Do not introduce a general-purpose framework or abstraction without a demonstrated need.
10. Zero coupling is not the goal. Explicit, stable, one-directional coupling is acceptable.

## 2. Dependency direction

The following is the default policy, subject to explicit contracts and ADRs:

- `core` is foundational and must not import `mt5`, `analysis`, `signals`, `chart`, `telegram`, `storage`, `monitoring`, or `backtesting`.
- `analysis` may depend on stable core contracts and pure calculation utilities. It must not depend on MT5, Telegram, chart rendering, monitoring, or storage implementations.
- `signals` may consume analysis/evidence public contracts and core contracts. Analysis must not import signals.
- `mt5` adapters may implement core contracts and expose normalized results. They must not import analysis or signals.
- `chart` may consume signal/analysis display contracts and invoke MT5 chart/object capabilities through ports/adapters. It must not own native object lifecycle or analytical rules.
- `telegram` may consume notification/message contracts and signal presentation DTOs. It must not import signal-engine internals or make signal decisions.
- `storage` implements persistence interfaces and stores versioned records/snapshots. It must not import domain internals to make domain decisions. Domain modules define the meaning of their state; storage owns persistence mechanics.
- `monitoring` consumes health/status/metric contracts and emits alert/notification requests. It must not own the lifecycle of the services it monitors.
- `backtesting` may consume market-data and analysis/signal public contracts through adapters. It must not become a hidden alternative implementation of live domain rules.
- `scripts` may import public module APIs to compose runtime behavior. Production modules must not import scripts.
- `tests` may import public APIs and selected internals only when explicitly testing that module's internal unit behavior. Production code must never import tests.

A concrete import may be allowed only when it does not violate these boundaries and is recorded in the dependency review. Prefer protocols/DTOs in stable contracts for cross-boundary calls.

## 3. Allowed communication patterns

### 3.1 Typed request/response
Use for a query or command requiring an immediate result. Define:
- request schema and version;
- response schema and version;
- caller/correlation/request identifiers as applicable;
- validation and error semantics;
- timeout/cancellation behavior;
- idempotency key for commands that may be retried;
- ownership of side effects.

Commands must be explicit about whether they mutate state. Queries must not mutate domain state.

### 3.2 Versioned events
Use for facts, completed operations, and state changes. Every event envelope must define:
- `event_id`;
- `event_type`;
- `schema_version`;
- `occurred_at` with an explicit UTC/time-source contract;
- `producer`;
- `correlation_id`;
- `causation_id` where applicable;
- aggregate/entity identifier where applicable;
- payload schema;
- delivery/ordering expectations where relevant.

Do not assume exactly-once delivery. Consumers must safely handle duplicate delivery where retries/replay are possible. Ordering guarantees must be explicit and scoped; do not infer global ordering.

### 3.3 Status/report messages
A status report communicates an observation or operation outcome. It must not grant the reporter authority over another module's state. Use stable status codes and sanitized diagnostic details.

## 4. Event bus and dispatcher constraints

- Bus owns transport, subscriptions, and delivery mechanics.
- Dispatcher owns handler registration/resolution and routing.
- Event schema and envelope are owned by `core.events`.
- Producers own event meaning and publish only after the stated fact/state transition is true.
- Consumers own their reaction and local state.
- Handlers must be bounded, observable, and safe under duplicate/retry behavior.
- Do not use events as an untyped dumping ground or as a substitute for a needed request/response.
- Do not place domain rules in bus middleware or dispatcher routing tables.
- Define backpressure, bounded queues, failure handling, dead-letter/retry behavior, and shutdown semantics before enabling asynchronous production flows.

## 5. Shared data and state rules

- One authoritative writer/owner per domain state.
- Other modules receive immutable DTOs/events or query a public API.
- Do not share mutable domain objects across module boundaries.
- Do not expose ORM entities, database sessions, MT5 package objects, or MQL5 implementation structs as cross-module contracts.
- Normalize external MT5 values at the adapter boundary; preserve raw provenance where required without leaking provider-specific types into domain logic.
- Define time, symbol identity, timeframe, price/volume precision, nullability, units, and version semantics explicitly.
- Unknown fields must be handled according to the schema's forward-compatibility policy; never silently reinterpret unknown values.
- Cache ownership, TTL, invalidation and staleness behavior must be explicit. A cache is not a second source of truth.

## 6. Failure isolation and resilience

Each module must define:
- expected failure categories;
- retryability and retry limits;
- timeout behavior;
- circuit-breaker or isolation behavior when justified;
- partial-result semantics;
- recovery and reconciliation behavior;
- shutdown and resource cleanup;
- observable status transitions.

Do not retry non-idempotent commands blindly. A failed downstream module must not leave the producer's state falsely marked as completed. Use outbox/inbox or reconciliation patterns where durable delivery guarantees are required.

## 7. Security and observability

- Secrets are injected through approved environment/secret mechanisms, never committed.
- Logs must use structured fields and correlation IDs with centralized redaction.
- Do not log passwords, tokens, full account identifiers, raw credentials, or unfiltered external objects/exceptions.
- Module health reports must be minimal and sanitized.
- Validate untrusted data at each external boundary.
- Apply least privilege to files, processes, network endpoints, and credentials.
- Security tests must include synthetic secret leakage and redaction cases.

## 8. MQL5/Python contract rules

- The bridge wire format is defined only in `docs/BRIDGE_PROTOCOL.md`.
- Message identifiers, request identifiers, correlation identifiers, session identifiers and batch identifiers are distinct concepts; do not reuse one field for another.
- Commands and events must be distinguishable.
- Include protocol version, schema version, timestamp semantics, source, status/error shape and idempotency/replay semantics where applicable.
- Python and MQL5 must validate required fields, types, ranges and unsupported versions.
- Unknown fields follow an explicit compatibility policy.
- No implementation may rely on undocumented field ordering or implicit type coercion.
- Bridge reconnect/recovery must reconcile outstanding requests and avoid duplicate side effects.

## 9. Dependency review and automated enforcement

Every PR that adds or changes imports/includes, public APIs, events, storage access, or runtime wiring must include:
1. updated dependency graph or a statement that it is unchanged;
2. owner and public contract for each new dependency;
3. cycle check;
4. proof that no private cross-module imports were introduced;
5. contract tests for changed boundaries;
6. regression tests for preserved behavior;
7. security/observability impact assessment.

Automated checks should be introduced when executable project configuration and package structure exist:
- Python import-cycle detection;
- import-linter or equivalent layered architecture rules;
- static typing and linting;
- contract/schema validation;
- test coverage of changed contracts;
- secret scanning;
- MQL5 include dependency review;
- CI rejection of unauthorized dependency direction.

Do not claim these checks are active until their configuration exists and CI execution is evidenced.

## 10. Change-control requirements

No file or capability may be removed, merged, renamed, or relocated merely to make the tree look cleaner. Before a structural change:
- describe the problem with evidence;
- identify affected owners and consumers;
- demonstrate feature preservation;
- provide migration/compatibility plan;
- update the responsibility matrix and architecture docs;
- obtain explicit project-owner approval.

If two modules appear to overlap, first define their distinct inputs, outputs, state ownership, and lifecycle. Preserve both when they serve distinct responsibilities. If true duplicate ownership remains, stop and request a decision; do not unilaterally delete or merge.

## 11. Definition of done for a module

A module is not implementation-complete because its directory or file exists. Acceptance requires:
- documented single responsibility and non-goals;
- named accountable owner;
- public, versioned contracts;
- explicit allowed dependencies;
- no dependency cycle;
- validated inputs and deterministic error behavior;
- safe logging and health reporting;
- independent unit tests;
- contract/conformance tests;
- relevant integration and regression tests;
- feature-preservation evidence;
- CI results and traceability to an approved requirement/decision.


## 12. Chart context and drawing dependencies

- `mt5.chart_context` may depend on `core` contracts and its own public `ChartContextPort`; concrete adapters are injected by the composition root. It must not import `mt5.terminal_bridge`, `analysis`, `signals`, `chart`, Telegram or storage internals.
- `analysis` consumes immutable chart/market snapshot contracts and pure calculation inputs only. It must not import `mt5`, `chart`, `signals`, network clients or persistence adapters.
- `analysis.trend_strength` and `analysis.entry_exit` depend only on analysis public contracts/pure helpers and Core value contracts. No chart object or terminal API is permitted.
- `signals` may consume documented Analysis DTOs and owns signal/risk/exit aggregation. It must not draw chart objects or call MT5.
- `contracts.drawing_port` is the sole canonical owner of neutral drawing DTOs, lifecycle requests/results, typed errors and the `DrawingPort` Protocol. It is standard-library-only and cannot import product modules, I/O, transport or MT5 SDK types.
- `chart` may consume analysis/signal presentation DTOs and `contracts.drawing_port`; it owns drawing plans, stable object identities, annotations and reconciliation. It must not import `mt5` or access the MT5 SDK directly.
- `mt5.graphical_objects` imports and implements `contracts.drawing_port.DrawingPort`; it owns native object execution and only application-namespaced objects. It must not import `chart` presentation or analysis internals.
- Only the composition root may import both `chart` and the concrete `mt5.graphical_objects` adapter, then inject the adapter through the `DrawingPort` contract.
- `mt5.chart_tools` owns native chart controls/properties; it does not own analysis or drawing-plan decisions.
- `mql5`/Bridge messages must use versioned contracts. Bridge fallback is permitted only for documented operations unavailable or unsafe through the Python adapter.
- The composition root injects concrete adapters into `mt5.chart_context` and `mt5.graphical_objects`, then wires `mt5.chart_context -> analysis -> signals/chart`. No module may import a future concrete adapter to bypass dependency injection.
- Network access is prohibited for live market-price acquisition and analysis. Any exception requires an explicit owner-approved ADR and a source-provenance test.

### 12.2 Approved neutral Drawing Port boundary — Option B

The project owner approved Option B. `contracts.drawing_port` is the one canonical contract owner. It defines immutable vendor-neutral DTOs, stable identity, lifecycle requests, typed results/errors and the `DrawingPort` Protocol. It owns no business decisions, native execution, transport or I/O.

The only permitted dependency direction is inward: `chart -> contracts.drawing_port` and `mt5.graphical_objects -> contracts.drawing_port`. Direct `chart -> mt5`, `mt5.graphical_objects -> chart`, and `contracts.drawing_port -> any product module` imports are forbidden. The composition root alone may import both concrete sides and inject the adapter. No duplicate DrawingPort definition is allowed.

The contract distinguishes create/update/delete/readback, scopes every object by chart/symbol/timeframe/application namespace/stable key, uses optimistic revisions for updates, requires idempotency keys for mutations, defines typed failure statuses, and requires preservation of user-created/foreign objects. Adapters document idempotency retention and native limitations. A missing concrete adapter fails closed with `UNAVAILABLE`.

The contract-only package is a Stage 0 supporting architecture artifact, not an accepted production Batch and not evidence that chart or native MT5 drawing is implemented. Affected production batches remain blocked until concrete adapter/DI/integration tests and real Windows terminal evidence pass.

### 12.1 Required automated boundary checks

CI must reject imports from `analysis` to `mt5`/network/chart/signals; from `chart` to MT5; from `mt5.graphical_objects` to `chart`; from `contracts` to any product module or I/O; and from `signals` to MT5 adapters. It must allow both `chart` and `mt5.graphical_objects` to depend on neutral `contracts.drawing_port`. Runtime tests must also prove object ownership, idempotent redraw, and preservation of user-created objects.

The Stage 0 static denylist also rejects known network, database and native-process entry points from `core`, `analysis`, `signals` and `chart`, including common HTTP/socket clients, FTP/SMTP/Telnet/XML-RPC clients, WebSocket/gRPC/ZeroMQ/SSH clients, database drivers/ORMs, `subprocess` and `ctypes`. This is a conservative known-import denylist, not a sandbox or proof against indirect calls, aliases hidden behind third-party wrappers, reflection, or runtime dependency injection. Any new I/O-capable dependency requires explicit architecture review and a regression test; static success never replaces runtime and provenance tests.


## 13. Port-first delivery and forward dependencies

A package may be delivered before its concrete external adapter only when its public port, DTOs, failure semantics, lifecycle, and deterministic contract tests are complete. The neutral drawing contract is delivered at `contracts.drawing_port`; it is not a second port owned by either consumer or adapter. No placeholder/no-op adapter may be exposed as a live implementation. The composition root must fail closed with a typed `UNAVAILABLE` result when the concrete adapter is not configured. This permits bottom-up independent development without importing future modules or pretending that an unimplemented capability is operational.

### 13.1 Object-ID boundary

`chart.object_ids` owns namespace/format constants, parsing and validation. `chart.object_identity` owns deterministic identity derivation from typed scope and evidence. The latter consumes the former; the former must not import the latter. They are separate modules with separate tests and no duplicate authority.


## 14. Non-transferable phase debt and hand-off control

This section is mandatory across all modules, Batches, PRs, and engineering phases. It complements the detailed delivery gate in `docs/IMPLEMENTATION_ROADMAP.md`.

1. A module or Batch must not hand unresolved in-scope debt to a consumer, downstream module, later Batch, integration phase, or cleanup phase. The producing phase remains accountable until the issue is corrected and verified.
2. A downstream consumer must not compensate silently for an upstream defect by adding duplicate validation, fallback behavior, undocumented coercion, shadow state, adapter workarounds, or alternate ownership. Such a workaround does not close the originating debt and may create a second defect.
3. Before a public contract is declared stable or consumed by the next layer, its owner, semantics, validation, versioning, errors, lifecycle, side effects, compatibility behavior, and required contract tests must be explicit and accepted.
4. Missing ownership, ambiguous responsibility, unresolved dependency direction, incompatible DTO/schema semantics, missing failure behavior, or unverified adapter behavior blocks the affected hand-off. Do not let downstream implementation guess the intended contract.
5. A phase finding must remain traceable to its originating requirement, module/contract, owner, correction, exact resolving commit, and verification evidence. Moving a finding to another issue, document, branch, or milestone does not resolve it.
6. A phase may record an unrelated external backlog item only after a written impact analysis proves it cannot affect the current module, public contract, security, correctness, tests, downstream consumers, or acceptance. The item must have an owner and explicit boundary. This narrow classification is not a waiver for defects in the current scope.
7. If a later module exposes a defect in an already accepted upstream contract, stop affected downstream work, reopen the earliest affected owner/phase, correct the source contract, and rerun all affected contract, integration, and regression tests. Do not normalize the defect in the consumer and pretend the producer was correct.
8. No module is accepted solely because its own unit tests pass if its public boundary, dependent contracts, integration behavior, security obligations, or required runtime evidence remain unverified.

**Hard rule:** an unresolved in-scope contract, ownership, implementation, test, security, compatibility, or evidence defect blocks the affected hand-off. No downstream module may inherit it as assumed behavior.


## 15. Enforced non-transferable debt lifecycle


- The machine-readable finding register is the acceptance input; prose labels alone never close a finding.
- Every finding requires a stable ID, status, severity, accountable owner, bounded scope and description.
- A finding may be CLOSED only with a full 40-character resolving commit SHA, named passing tests, and an independent verifier (not the finding owner) who records PASS against that same SHA.
- Missing owner/scope, malformed SHA, missing tests, skipped/failed mandatory checks, or absent independent verification keeps the phase BLOCKED.
- A phase with any OPEN, IN_PROGRESS or BLOCKED in-scope finding is BLOCKED. No later Batch or phase may inherit it.
- The acceptance evaluator returns ELIGIBLE only when all findings are valid and CLOSED, all required checks are PASS, an independent review is APPROVED, and explicit owner acceptance is recorded. ELIGIBLE is not automatic approval or merge authorization.
- A downstream discovery that traces to an upstream contract reopens the earliest affected finding and stops dependent work; a downstream workaround cannot close it.

The executable implementation is `tools/governance.py`; adversarial tests live in `tests/test_stage0_governance.py`. Run `python tools/governance.py --require-eligible` only at a formal phase-closure attempt. A BLOCKED result is the expected state while remediation is in progress. CI tests the evaluator without falsely requiring Stage 0 to be closed on every remediation commit.