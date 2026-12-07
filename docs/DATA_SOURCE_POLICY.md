# Live Market Data Source Policy

**Repository:** MetaTrader-5.1  
**Status:** Proposed normative project policy  
**Python target:** 3.13.17  
**Scope:** Live technical analysis and chart visualization

## 1. Authoritative live source

The selected chart in the connected MetaTrader 5 terminal is the primary visual context. The system may use its price, bars, ticks, symbol metadata, timeframe and chart-visible context. For multi-timeframe analysis, it may request additional bars/ticks only from the same connected MT5 terminal, retaining a separate symbol/timeframe/source identity for every context.

## 2. Prohibited live market-data sources

Live technical analysis must not obtain or merge market prices from external websites, third-party APIs, broker REST endpoints, external quote services or unrelated terminals. Network-based market-data fallback is prohibited. A failure to read the selected chart/terminal must be reported as unavailable or stale; it must not silently switch source.

## 3. Chart identity and context

Every analysis snapshot must identify chart ID (where applicable), symbol, timeframe, source terminal/session, bar/tick time range, capture time, completeness and whether the current bar is provisional. The active chart is the drawing target; supplementary timeframes are read-only analysis contexts unless a separate chart is explicitly selected. A symbol or timeframe change invalidates incompatible cached context and triggers a new snapshot.

## 4. Separate capabilities

Economic-calendar events, news, fundamentals and account information are not chart-price data. They remain separate optional capabilities and must never be represented as if sourced from the chart. Enabling them requires explicit product approval and provenance labels.

## 5. Historical testing

Backtesting may replay historical bars/ticks captured from the MT5 terminal or a separately approved immutable dataset. Each dataset must record provenance, acquisition time, symbol, timeframe, coverage, timezone and integrity checks. Live and replay sources must not be silently mixed.

## 6. Failure behavior

If chart context is missing, stale, incomplete or inconsistent, the analysis must return a typed non-success status with reasons. It must not invent candles, infer missing prices or fall back to external market feeds.

## 7. Verification

Tests must prove that live analysis consumes only the selected chart and same-terminal timeframe adapters, source changes are rejected, stale data is surfaced, and no network client is reachable from analysis or live market-data paths. Windows integration tests must validate behavior against an actual MT5 terminal.

## 8. Change control

Any exception requires an explicit owner-approved ADR that names the source, purpose, scope, data provenance, failure behavior, security review and tests. No implementation may weaken this policy by adding an undocumented fallback.
