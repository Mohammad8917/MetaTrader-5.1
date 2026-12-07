# MT5 Native Tool and Visual Analyst Coverage

**Repository:** MetaTrader-5.1  
**Status:** Proposed coverage and acceptance register  
**Primary live source:** Active MT5 chart; supplementary timeframe contexts from the same connected terminal only  
**Python target:** 3.13.17 (Windows MetaTrader5 compatibility gate remains open)

This document describes intended capability coverage. A listed path is a planned owner, not evidence that the implementation exists or works.

## 1. Chart context and terminal access

| Capability | Planned owner | Required observable result | Verification |
|---|---|---|---|
| Active chart identity | `mt5.chart_context.active_chart` | Stable chart ID, symbol and timeframe | Chart switch integration test |
| Snapshot and data completeness | `mt5.chart_context.chart_snapshot` | Timestamped, validated OHLC/tick context with completeness state | Missing/stale/partial data tests |
| Visible range | `mt5.chart_context.visible_range` | Visible time/price bounds and viewport changes | Zoom/scroll integration test |
| Supplementary timeframes | `mt5.chart_context.timeframe_context` | Same-terminal data with explicit symbol/timeframe identity | MTF source identity test |
| Chart lifecycle events | `mt5.chart_context.chart_events` | Ordered symbol/timeframe/resize/reload events | Event ordering and reconnect tests |

## 2. Analysis coverage

| Analysis capability | Planned owner | Required evidence |
|---|---|---|
| Swing highs/lows and pivots | `analysis.swings` | Pivot anchors, confirmation state, no future-data leakage |
| Trend and market structure | `analysis.structure` | Direction, HH/HL or LH/LL structure, BOS/CHoCH rules |
| Support/resistance | `analysis.levels` | Zone bounds, touches, rejections, break/retention evidence |
| Trendlines and channels | `analysis.trendlines` | Anchor swings, touch count, slope, invalidation |
| Liquidity and sweeps | `analysis.liquidity` | Equal levels, sweep/reclaim evidence |
| Order blocks and FVG | `analysis.order_blocks`, `analysis.fair_value_gaps` | Formation rule, bounds, mitigation/invalidation state |
| Momentum | `analysis.momentum` | Candle/impulse/pullback evidence |
| Trend strength/weakness | `analysis.trend_strength` | Measurable components, thresholds, classification and explanation |
| Regime/tool selection | `analysis.regime` | Market state and why tools are enabled/disabled |
| Multi-timeframe alignment | `analysis.multi_timeframe` | Per-timeframe findings and conflict handling |
| Entry/invalidation/targets | `analysis.entry_exit` | Setup condition, invalidation, stop reference and staged targets |
| Evidence provenance | `analysis.evidence` | Source snapshot, ruleset version, timestamps and evidence graph |

## 3. Native drawing coverage

| Visual output | Planned owner | Required chart behavior |
|---|---|---|
| Trendlines/channels | `mt5.graphical_objects` via `chart.drawing_plan` | Draw using confirmed swing anchors; extend/update under explicit rules |
| Swing high/low labels | `chart.annotation_manager` + native object adapter | Distinguish provisional from confirmed pivots |
| Support/resistance zones | `mt5.graphical_objects` | Render bounded zones, not misleading single-price precision |
| BOS/CHoCH | `chart.drawing_plan` | Mark break level, event bar and confirmation rule |
| Entry/invalidation/stop | `chart.drawing_plan` | Label candidate vs validated setup; never imply order execution |
| Targets and exits | `chart.drawing_plan` | Show staged targets/partial exit and invalidation state |
| Trend strength/weakness | `chart.annotation_manager` | Show classification plus concise reasons |
| Fibonacci and native tools | `mt5.graphical_objects` | Use native MT5 object types where supported |
| Object update/recovery | `chart.chart_reconciliation` | Idempotent update, ownership-safe cleanup and drift report |

## 4. Object ownership and rendering invariants

1. Every object has a deterministic ID namespaced to this application, chart, symbol, timeframe and analytical finding.
2. Every object links to the analysis/evidence ID and ruleset version that produced it.
3. Replaying the same drawing plan produces no duplicate objects.
4. Only application-owned objects may be updated or removed. User-created objects are preserved.
5. Provisional/live-bar annotations are visually distinct from confirmed historical annotations.
6. A rendering failure does not alter the underlying analysis result.
7. Symbol/timeframe/chart changes reconcile only the relevant scoped objects.
8. No historical annotation may be silently backdated or rewritten to imply information was known earlier.

## 5. Source and non-goals

- Live price data comes only from the active MT5 chart and explicitly requested supplementary contexts from the same connected MT5 terminal.
- No external market-price API, website, broker REST feed or silent fallback is allowed.
- Economic calendar, news and fundamentals are separate optional contexts, not chart-price sources.
- Drawing an entry, stop or target is not an order. Autonomous order execution is outside this visual-analysis requirement.
- No human-level judgment, profitability or future-price certainty is claimed.

## 6. Release acceptance

The feature is accepted only after:
- focused unit and property tests for each analysis rule;
- contract tests for chart context and drawing commands;
- replay tests proving no look-ahead bias and stable historical annotations;
- tests proving idempotent redraw and preservation of user objects;
- Windows integration against a real MT5 terminal showing drawings on the intended chart;
- source-provenance tests proving no external live price source is used;
- independent review of false positives, false negatives, invalidation and edge cases.

Mocks and static tree entries are necessary planning artifacts, not proof of native terminal behavior.
