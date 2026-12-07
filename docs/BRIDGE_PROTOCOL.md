# Bridge Protocol — Python / MQL5

**Repository:** MetaTrader-5.1  
**Protocol schema version:** 1.0.0  
**Status:** Normative logical message contract; transport binding is a separate blocking ADR  
**Owners:** `mt5.terminal_bridge` (Python transport/adaptation), `mql5` (terminal-side execution)  
**Canonical event envelope:** `core.events`

## 1. Scope and non-goals

This document defines the cross-language message semantics shared by Python and MQL5. It does not define market-analysis rules, signal decisions, order execution, or native chart drawing policy. It does not authorize an external market-price source.

The protocol is transport-independent at this revision. A separate owner-approved transport ADR must specify connection direction, framing, authentication, endpoint/port policy, timeouts, resource limits, and terminal allow-list setup before any socket/file/HTTP transport implementation is accepted. A transport must not silently change the message contract below.

## 2. Versioning and compatibility

- `protocol_version` identifies the wire-contract major/minor version (for example `1.0`).
- `schema_version` identifies the envelope schema; the command payload carries its own `payload_schema_version`.
- Major mismatch is a hard incompatibility: reject the message and return `PROTOCOL_VERSION_UNSUPPORTED`.
- A newer minor version may add optional fields only. Required fields, field meaning, units, enum values, ordering semantics, and existing error semantics must not change.
- Unknown fields are ignored only when the negotiated major version matches and the receiving schema explicitly permits extension fields. Unknown enum values are rejected unless the field definition explicitly says otherwise.
- No implicit type coercion, truncation, locale-dependent parsing, or positional-field interpretation is permitted.
- Both endpoints advertise supported protocol major/minor and schema versions during handshake.

## 3. Message envelope

Every message is a UTF-8 JSON object conforming to the normative machine-readable envelope schema at `schemas/bridge/envelope.schema.json`. The common `COMMAND` payload conforms to `schemas/bridge/command_payload.schema.json`; each operation must additionally define its own versioned `arguments` and result schema before implementation. The schema is normative; the table below explains the meaning of each field.

Every message is a UTF-8 JSON object with these required top-level fields:

| Field | Type | Meaning |
|---|---|---|
| `protocol_version` | string | Negotiated protocol version |
| `schema_version` | string | Envelope schema version |
| `message_id` | UUID string | Unique identity of this individual message |
| `message_type` | enum | `HELLO`, `HELLO_ACK`, `COMMAND`, `COMMAND_RESULT`, `EVENT`, `STATUS`, `ERROR`, `CANCEL`, `HEARTBEAT`, `GOODBYE` |
| `session_id` | UUID string | One live bridge session; changes after a new handshake |
| `correlation_id` | UUID string | End-to-end operation trace; shared across related messages |
| `request_id` | UUID string or null | One request/response interaction; never reused as message_id |
| `batch_id` | UUID string or null | One explicitly grouped set of operations; not a request or session identifier |
| `sequence` | unsigned integer | Monotonic per direction and session; gaps are detectable |
| `sent_at_utc` | RFC 3339 UTC string | Sender wall-clock timestamp; not a monotonic duration source |
| `source` | object | Endpoint identity: `role`, `terminal_instance_id`, `component` |
| `status` | enum or null | `OK`, `ACCEPTED`, `REJECTED`, `FAILED`, `PARTIAL`, `CANCELLED`, `UNAVAILABLE`, `STALE` |
| `payload` | object | Message-type-specific validated body |
| `error` | object or null | Standard error object; required for ERROR and failed results |

The identifiers are deliberately distinct:
- `message_id`: identity of one envelope.
- `request_id`: identity of one request and its terminal result.
- `correlation_id`: identity of a trace spanning multiple requests/events.
- `session_id`: identity of one established connection session.
- `batch_id`: identity of an explicitly grouped operation set.

A receiver must reject malformed UUIDs, duplicate message IDs within its replay window, invalid sequence values, missing required fields, invalid enum values, and payloads that violate their schema. Sequence numbering starts at 1 independently in each direction for each newly negotiated session; reconnecting creates a new sequence space.

## 4. Handshake and session lifecycle

1. Python and MQL5 exchange `HELLO` / `HELLO_ACK` before application commands.
2. The initiator proposes a fresh UUID as the provisional `session_id` in `HELLO`; `HELLO_ACK` must echo it. The session is not ACTIVE merely because this identifier exists.
3. Handshake advertises protocol versions, supported schema versions, endpoint role, stable terminal instance identity, capabilities, and maximum payload size.
4. The session becomes ACTIVE only after a mutually compatible version is selected and the peer identity is authenticated.
5. A terminal restart, transport reconnect, protocol reset, or endpoint identity change creates a new `session_id`.
6. Requests from an old session are never silently replayed into a new session.
7. On disconnect, outstanding requests become `UNAVAILABLE` unless their operation-specific idempotency/reconciliation policy proves safe recovery.
8. `GOODBYE` is best-effort; correctness must not depend on receiving it.

Session states: `DISCONNECTED` -> `CONNECTING` -> `NEGOTIATING` -> `ACTIVE` -> `DEGRADED` or `CLOSING` -> `DISCONNECTED`.

## 5. Commands, results, events and status

- `COMMAND` is a request to perform one explicitly named adapter operation.
- `COMMAND_RESULT` completes a request and repeats its `request_id` and `correlation_id`.
- `EVENT` reports a fact that has already occurred; it is not a command.
- `STATUS` reports observed endpoint/session health; it cannot mutate the other endpoint's state.
- `CANCEL` requests cancellation. It does not guarantee cancellation if the operation has crossed a non-cancellable native boundary.
- `HEARTBEAT` carries liveness and sequence information only; it is not proof that MT5 data is fresh.

Every `COMMAND` payload must conform to `schemas/bridge/command_payload.schema.json`: it declares an allowlisted operation, payload schema version, bounded `timeout_ms` (1–600000 milliseconds), effect (`READ_ONLY` or `STATE_MUTATING`), idempotency key and arguments. Read-only commands must set `idempotency_key` to null; state-mutating commands must provide a UUID key. The operation-specific schema validates `arguments` before dispatch. `COMMAND_RESULT` must repeat the operation, payload schema version, `request_id` and `correlation_id` of its initiating command; its operation-specific result schema is mandatory before that operation is implemented. No command in this protocol may place, modify, or close a trade. State-mutating operations are limited to explicitly authorized terminal/chart presentation capabilities.

## 6. Standard error object

```json
{
  "code": "CHART_CONTEXT_UNAVAILABLE",
  "category": "UNAVAILABLE",
  "message": "The selected chart context is not available.",
  "retryable": true,
  "details": {
    "component": "chart_context"
  }
}
```

Required fields: `code`, `category`, `message`, `retryable`. `details` keys are restricted by the envelope schema to an explicit allowlist; values are bounded scalar diagnostics only. Raw exceptions, stack traces, passwords, account identifiers, tokens, local paths, and arbitrary terminal objects must not cross the bridge.

Stable categories: `VALIDATION`, `UNAVAILABLE`, `STALE`, `TIMEOUT`, `CANCELLED`, `CONFLICT`, `UNSUPPORTED`, `SECURITY`, `INTERNAL`.

Status semantics are normative:

| Status | Meaning |
|---|---|
| `OK` | Operation completed successfully; result is complete |
| `ACCEPTED` | Request was validated and accepted, but is not yet complete |
| `REJECTED` | Request was not executed because validation, authorization, capability or version checks failed |
| `FAILED` | Execution was attempted but did not complete successfully; a standard error object is required |
| `PARTIAL` | A valid partial result exists; payload must explicitly identify incompleteness and continuation/recovery semantics |
| `CANCELLED` | Cancellation was confirmed; a cancellation request alone is not this status |
| `UNAVAILABLE` | Required endpoint/dependency is unavailable; retryability is stated in the error object |
| `STALE` | Referenced chart/market snapshot or session context is no longer current enough for the operation |

## 7. Time, market context and data provenance

- All protocol timestamps are RFC 3339 UTC with explicit `Z`; no local-time strings.
- Market timestamps retain the broker/terminal source timestamp and an explicit normalized UTC representation; do not overwrite source time.
- `sent_at_utc` is diagnostic metadata and must not be used as candle time or execution ordering.
- Every chart/market payload must carry `terminal_instance_id`, `chart_id` where applicable, `symbol`, `timeframe`, source bar/tick range, capture time, completeness and provisional/confirmed state.
- Price/volume values are finite JSON numbers with documented units and precision; NaN and Infinity are forbidden. Values must not be silently rounded or truncated.
- Live price data must originate only from the selected MT5 chart or explicitly requested supplementary contexts from the same connected terminal, in accordance with `DATA_SOURCE_POLICY.md`.

## 8. Idempotency, replay and ordering

- Every `STATE_MUTATING` command must include a UUID `idempotency_key` scoped to the terminal instance and operation; read-only commands must not supply one.
- The receiver stores/reports the outcome for the documented replay window. Repeating the same key and identical payload returns the prior outcome; same key with a different payload is rejected as `IDEMPOTENCY_CONFLICT`.
- Read-only queries may be retried only within their deadline and session policy.
- Sequence numbers start at 1 and are monotonic per sender direction and session. They do not imply global ordering across both directions.
- Event delivery is at-least-once unless a transport ADR and implementation evidence establish stronger semantics. Consumers must tolerate duplicates.
- No exactly-once claim is permitted.

## 9. Payload and resource limits

- JSON object keys are strings; duplicate keys are rejected.
- Maximum envelope size is negotiated and capped at 1 MiB unless a separately reviewed payload profile justifies a smaller/larger bound.
- Arrays, strings, nesting depth, and event rates must have explicit limits in each payload schema.
- Large history/market-data payloads must be paged or chunked with stable batch identity, chunk index/count, checksum, and explicit completion status.
- A partial batch is never represented as complete.

## 10. Required command families

The initial protocol capability registry may include:
- chart identity/snapshot/visible range retrieval;
- chart lifecycle and timeframe-change events;
- native chart property operations;
- indicator handle/value operations;
- application-owned graphical object create/update/read/delete;
- terminal status and heartbeat.

Each operation requires its own schema, authorization, idempotency class, timeout, failure mapping, and contract tests before implementation. This list is a capability inventory, not permission to implement all commands at once.

## 11. Security requirements

- The transport ADR must restrict the endpoint to loopback/local IPC unless a separately approved security review permits otherwise.
- The transport must authenticate the peer and protect message integrity. A loopback-only bind is not, by itself, authentication.
- No broker password, trading credential, Telegram token, full account identifier, or unrestricted terminal object is permitted in payloads or logs.
- Reject oversized, malformed, replayed, out-of-session, unauthorized, or unsupported messages before dispatch.
- Apply per-command authorization and bounded rate/queue limits.
- Do not expose a bridge listener on a public interface by default.
- Security tests must cover invalid peer, malformed envelope, replay, oversized payload, secret redaction, and session mismatch.

## 12. Transport decision gate

The message contract is defined here; the transport is intentionally not guessed. Before implementing `mt5.terminal_bridge` or MQL5 transport code, an owner-approved ADR must compare at least:
- local TCP loopback using MQL5 Socket APIs (including terminal allow-list, authentication, framing, reconnect and backpressure);
- an OS-local IPC alternative with a documented MQL5-compatible implementation.

The ADR must include a threat model, exact framing, endpoint lifecycle, authentication/key handling, Windows firewall/terminal configuration impact, failure/recovery behavior, performance limits, and a working Windows proof of concept. The selected transport must satisfy this document without weakening security or data provenance.

## 13. Conformance test matrix

| Test family | Required cases |
|---|---|
| Schema | Missing/extra/unknown fields, wrong types, malformed UUIDs, invalid enums |
| Versioning | Same major/minor extension, unsupported major, unsupported schema |
| Identity | message/request/correlation/session/batch IDs remain distinct |
| Ordering | Duplicate IDs, sequence gaps, out-of-order delivery, reconnect sequence reset |
| Lifecycle | Handshake, disconnect, reconnect, stale session, graceful close |
| Failure | Timeout, cancellation, unavailable endpoint, partial batch |
| Idempotency | Same key/same payload, same key/different payload, replay after reconnect |
| Security | Oversize, malformed, unauthorized peer, secret redaction, injection payload |
| Market provenance | Same-terminal source identity, stale/incomplete snapshot, no external fallback |
| Drawing safety | Application-owned namespace, no mutation/deletion of user-owned objects |

## 14. Normative references

- MQL5 Network Functions: https://www.mql5.com/en/docs/network
- MQL5 SocketCreate: https://www.mql5.com/en/docs/network/socketcreate
- MQL5 SocketSend: https://www.mql5.com/en/docs/network/socketsend
- Python socket module: https://docs.python.org/3/library/socket.html
- Project live data rules: `DATA_SOURCE_POLICY.md`
- Project module ownership: `MODULE_RESPONSIBILITY_MATRIX.md`
