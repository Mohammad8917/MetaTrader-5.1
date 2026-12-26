# Reliability, Concurrency and Observability Standard

**Repository:** MetaTrader-5.1  
**Status:** Proposed normative engineering standard; runtime behavior and enforcement are not yet verified.  
**Scope:** Python components, MQL5 integration, background work, terminal/broker sessions, queues, storage, and operational telemetry.  
**Authority:** This document owns detailed reliability, lifecycle, concurrency, and observability controls. Architecture and Dependency Rules retain ownership of module boundaries and dependency direction.

## 1. Reliability objectives and failure states

1. Critical components MUST define measurable reliability expectations appropriate to their role, including applicable latency, freshness, data-loss tolerance, recovery time, and safe degraded behavior.
2. Objectives MUST derive from verified user and system requirements; generic availability percentages MUST NOT be invented.
3. Critical operations MUST define normal, degraded, failed, and recovery states.
4. Failure MUST be visible and MUST NOT silently produce plausible but incorrect output.

## 2. Deadlines, cancellation, and retries

1. External or potentially blocking operations MUST have explicit deadlines or timeouts.
2. Timeout budgets MUST propagate across nested calls so total latency remains bounded.
3. Runtime deadlines, timeout expiry, and elapsed-time calculations MUST use a monotonic clock; wall-clock time MUST NOT determine elapsed duration or timeout expiry.
4. Cancellation MUST be cooperative, propagated through owned work, and safe with respect to partially completed operations.
5. Retries MUST be bounded, observable, and restricted to transient failures.
6. Retries MUST be limited to idempotent operations or operations protected by idempotency keys or transaction semantics.
7. Retry policies MUST use backoff and jitter where repeated attempts could synchronize. Validation, authorization, and deterministic business failures SHOULD NOT be retried.

## 3. Resource and task lifecycle

1. Every task, thread, process, connection, lock, file handle, queue worker, and external session MUST have an explicit owner and shutdown path.
2. Startup MUST NOT report readiness before required dependencies are ready.
3. Shutdown MUST stop accepting new work before teardown, then cancel or drain in-flight work according to a documented policy.
4. Shutdown MUST release acquired resources and report incomplete cleanup rather than silently claiming success.
5. Background work MUST be supervised; exceptions MUST propagate to the responsible supervisor or owner.
6. Queue, pool, buffer, and concurrency limits MUST be explicit.

## 4. Concurrency safety

1. Every shared mutable state MUST have a documented ownership or synchronization model.
2. Prefer message passing, immutable snapshots, or single-writer ownership where appropriate.
3. Locks MUST be narrowly scoped. Lock ordering and ownership MUST be documented where deadlock risk is non-trivial.
4. GUI and terminal APIs MUST be called only from supported threads and execution contexts.
5. Event-loop code MUST NOT perform blocking I/O or CPU-heavy work directly.
6. Cross-thread and cross-process communication MUST use documented thread-safe mechanisms.
7. Messages MUST be validated at the receiving boundary before action.
8. Critical concurrency flows MUST be tested for applicable races, deadlocks, lost updates, cancellation, shutdown, duplicate work, ordering, and partial failures.

## 5. Idempotency and transactional behavior

1. Operations that may repeat due to timeout, reconnect, or retry MUST define idempotency.
2. State-changing operations MUST define atomicity boundaries, consistency guarantees, and recovery behavior.
3. Partial completion MUST be detectable and have an explicit reconciliation path.
4. Exactly-once delivery MUST NOT be claimed without a defensible mechanism. At-least-once delivery with idempotent handling SHOULD be preferred where appropriate.

## 6. Observability and health

1. Production-capable components MUST emit structured logs with stable event names and appropriate severity.
2. Correlation/trace identifiers MUST be preserved when work crosses component boundaries.
3. Metrics SHOULD cover applicable request counts, errors, latency distributions, queue depth, resource saturation, stale data, and retry rates.
4. Multi-process workflows SHOULD use tracing with propagated context.
5. Telemetry MUST be actionable, bounded in cardinality, privacy-aware, and safe from secret leakage.
6. Logging MUST NOT alter business behavior or block critical execution paths.
7. Health checks MUST distinguish liveness from readiness. A component alive but unable to serve its contract MUST NOT report ready.
8. Degraded modes MUST be explicit, bounded, and visible. Recovery MUST verify identity, data freshness, and authoritative state before sensitive operations resume.

## 7. Acceptance evidence

A reliability evidence bundle MUST link applicable failure-mode analysis, timeout budgets, cancellation and concurrency tests, lifecycle tests, idempotency/reconciliation tests, resource limits, telemetry checks, health behavior, and recovery exercises to the exact reviewed commit.
