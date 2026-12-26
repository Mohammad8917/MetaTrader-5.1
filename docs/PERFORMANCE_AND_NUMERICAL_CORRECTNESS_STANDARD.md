# Performance and Numerical Correctness Standard

**Repository:** MetaTrader-5.1  
**Status:** Proposed normative engineering standard; performance and numerical behavior are not yet verified.  
**Scope:** Python and MQL5 analysis, market-data handling, indicators, backtesting, chart calculations, and performance-critical runtime paths.  
**Authority:** This document owns performance measurement and numerical correctness. Data Source Policy owns live-source selection; Testing and Verification owns test layers and coverage gates.

## 1. Performance engineering

1. Performance requirements MUST state measurable workloads and budgets before optimization. Measures may include latency percentiles, throughput, memory, CPU, startup time, queue delay, and data freshness.
2. Benchmarks MUST document environment, Python version, dependencies, input distribution, warm-up, repetitions, and measurement method.
3. Optimization MUST NOT be based solely on intuition. Representative workloads SHOULD be profiled before material optimization.
4. Benchmark results MUST be reproducible enough to compare changes. Environment noise and confidence limitations MUST be recorded.
5. Critical paths SHOULD have baseline benchmarks and regression thresholds. Thresholds MUST account for measurement variance and hardware/environment differences.
6. Performance gates MUST use representative workloads; tiny synthetic inputs or unstable shared runners alone are insufficient.
7. A detected performance regression MUST be investigated and receive an explicit accept/reject decision.

## 2. Memory and resource behavior

1. Unbounded caches, queues, histories, and buffers MUST NOT be used.
2. Capacity limits, eviction/retention policies, and resource limits MUST be explicit.
3. Memory allocation and retention SHOULD be measured for long-lived processes and large datasets.
4. Streaming or chunked processing SHOULD be used where it materially reduces peak memory.

## 3. Numeric representation and units

1. Numeric representation MUST follow domain semantics:
   - Integer ticks or fixed-point representation where exact step identity is required.
   - Decimal arithmetic where decimal exactness and controlled rounding are required.
   - Binary floating point for numerical/statistical algorithms when its error model is understood.
2. Numeric conversions MUST define precision, rounding mode, and overflow behavior.
3. Incompatible price, points, tick size, tick value, volume, currency, and time units MUST NOT be silently mixed or compared.
4. Tolerances MUST derive from algorithmic and domain error budgets, not arbitrary constants.
5. Financial or tick-step identity MUST NOT depend on naive binary floating-point equality where exact step semantics are required.

## 4. Numerical edge cases and analytical validity

Relevant numerical tests MUST include NaN, positive and negative infinity, signed zero, overflow, underflow, rounding boundaries, precision loss, empty samples, and invalid dimensions.

1. Algorithms MUST distinguish unavailable or missing data from legitimate zero-valued data.
2. Algorithms MUST define deterministic behavior for missing or degenerate data and MUST NOT silently emit plausible but invalid measurements.
3. Statistical code MUST document its assumptions.
4. Historical analysis MUST prevent data leakage and look-ahead bias.

## 5. Time and market-data correctness

1. Public and system-boundary timestamp contracts MUST use timezone-aware timestamps. Naive datetimes MUST NOT cross those boundaries.
2. UTC SHOULD be the canonical storage and interchange timezone where suitable.
3. Monotonic clocks MUST be used for benchmark and performance-duration measurement. Runtime deadline and timeout clock behavior is owned by the Reliability and Observability Standard.
4. Market-data contracts MUST preserve event time and receive time as distinct values where they differ.
5. Market-data contracts MUST define source, symbol, timeframe, units, precision, freshness, ordering, gaps, and validity. Live source selection remains governed by [Data Source Policy](DATA_SOURCE_POLICY.md).
6. Stale, duplicate, delayed, and out-of-order market-data events MUST be detected or explicitly tolerated by contract.

## 6. Acceptance evidence

Acceptance evidence MUST include applicable benchmark specifications and results, profiler output for critical paths, memory/resource tests, numeric invariants, precision and rounding tests, market-data unit metadata, and freshness/order tests. Evidence MUST identify the exact commit and environment. No performance or numerical-correctness claim may be made without the corresponding evidence.
