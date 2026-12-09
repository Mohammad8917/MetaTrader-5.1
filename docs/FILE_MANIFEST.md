# File Implementation Manifest

**Repository:** Mohammad8917/MetaTrader-5.1  
**Status:** Revised planning proposal; implementation has not started  
**Project version baseline:** 0.1.0 (proposed)  
**Python target:** 3.13.17 (owner-specified target; Windows MetaTrader5 package compatibility remains a mandatory verification gate)  
**Required author metadata:** hasanzadeh

## Counting and ordering rules

- The production inventory contains 189 unique planned files.
- Each batch contains exactly 10 production files, except the final batch which contains the remaining files.
- Tests, fixtures, configuration, CI, documentation and generated artifacts are supporting files and are not counted. Stage 0 security exceptions are restricted to exact fingerprints in `.gitleaksignore` and explained in `docs/SECURITY_SCAN_ALLOWLIST.md`; broad detector suppression is prohibited. Repository merge enforcement is specified in `docs/BRANCH_PROTECTION_POLICY.md`; legacy refs and regression findings are recorded in `docs/LEGACY_INVENTORY.md`.
- Batch order is dependency-oriented: core contracts and MT5 access first; chart-context and native-object packages then implement complete typed ports with injected adapters; the concrete Python/MQL5 bridge transport is delivered only after the protocol and transport ADR gates; pure analysis, decisions, chart presentation and supporting runtime subsystems follow.
- No production file is considered implemented because it appears in this manifest.
- Existing capabilities and paths are preserved. Additions do not authorize deletion, merging, renaming or relocation.
- The README production target tree and this manifest must always match exactly. The actual Git production tree must equal the union of batches marked accepted in docs/IMPLEMENTATION_STATUS.json; planned future files are not expected in Git. Any missing accepted file or unapproved production path blocks the next batch.

## قانون توقف و همسانی اجباری شاخه‌ها (قفل بین‌مرحله‌ای)

این قانون برای تمام مراحل، Batchها و PRها اجباری و غیرقابل‌چشم‌پوشی است:

1. در هر لحظه فقط یک Batch تولیدی می‌تواند در حال اجرا یا بازبینی باشد؛ Batch بعدی تا بسته‌شدن کامل مرحله جاری ممنوع است.
2. پیش از آغاز هر Batch، شاخه آن باید از آخرین main ساخته شده باشد و مقایسه GitHub باید دقیقاً 0 ahead / 0 behind را در نقطه شروع نشان دهد.
3. پس از تکمیل Batch، تمام تست‌ها، کنترل معماری، بازبینی مستقل و معیارهای پذیرش باید موفق باشند؛ سپس PR همان Batch ادغام می‌شود.
4. بعد از ادغام، شاخه مرحله باید با main مقایسه شود و فقط در صورت 0 ahead / 0 behind، برابری SHAها، نبود PR بازِ متعلق به همان Batch و ثبت شواهد، مرحله بسته محسوب می‌شود.
5. اگر حتی 1 commit جلوتر یا 1 commit عقب‌تر باشد، اختلاف فایل/درخت وجود داشته باشد، CI ناموفق/درحال اجرا باشد یا PR باز بماند، وضعیت مرحله «متوقف» است و آغاز Batch بعدی ممنوع است.
6. اصلاح اختلاف باید با بررسی commitها و علت واگرایی انجام شود؛ حذف commit، force-push، بستن صوری PR یا نادیده‌گرفتن اختلاف راه‌حل قابل‌قبول نیست.
7. موجودی هدف تولیدی در README و FILE_MANIFEST باید دقیقاً ۱۸۹ مسیر یکتا و تخصیص یکسان داشته باشد. درخت واقعی Git در هر مرز مرحله باید دقیقاً با مجموع Batchهای پذیرفته‌شده در docs/IMPLEMENTATION_STATUS.json برابر باشد؛ فایل‌های برنامه‌ریزی‌شده آینده نباید به‌اشتباه به‌عنوان فایل پیاده‌سازی‌شده شمرده شوند. هر مسیر تولیدی خارج از Batchهای پذیرفته‌شده یا هر مسیر پذیرفته‌شده مفقود، Gate را می‌بندد.
8. شمارش ahead/behind فقط تعداد commitهای متمایز در مقایسه دو ref است، نه تعداد فایل یا نقص. معیار نهایی، همسانی refها و شواهد Git است.
9. فهرست Batchهای پذیرفته‌شده فقط پس از CI سبز روی SHA دقیق، تست کامل، بازبینی مستقل و ادغام به‌روزرسانی می‌شود. هیچ وضعیت دستی یا ادعای متنی جای شواهد را نمی‌گیرد.

**قاعده قطعی:** هیچ مرحله‌ای به دلیل فشار زمانی، آماده‌بودن بخشی از کد یا وجود فایل در درخت، حق عبور از این قفل را ندارد.

## Fixed Batch 01 — Core contracts and first MT5 adapter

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

**Dependencies:** Core uses only standard-library primitives. The first MT5 adapter may consume Core public contracts but must keep the official MetaTrader5 package behind the adapter boundary.

## Revised production allocation

### Batch 01 — dependency sequence 1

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

### Batch 02 — dependency sequence 2

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `mt5/connection/reconnect.py` | سیاست بازیابی اتصال |
| 2 | `mt5/terminal/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 3 | `mt5/terminal/terminal_info.py` | مسئولیت محدود به قابلیت terminal info |
| 4 | `mt5/terminal/terminal_state.py` | مسئولیت محدود به قابلیت terminal state |
| 5 | `mt5/terminal/terminal_events.py` | مسئولیت محدود به قابلیت terminal events |
| 6 | `mt5/symbol_metadata/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 7 | `mt5/symbol_metadata/models.py` | مدل مشخصات نماد |
| 8 | `mt5/symbol_metadata/discovery.py` | کشف نماد |
| 9 | `mt5/market_data/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 10 | `mt5/market_data/timeframes.py` | شناسه و نگاشت تایم‌فریم |

### Batch 03 — dependency sequence 3

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `mt5/market_data/timeutil.py` | قواعد زمان و UTC |
| 2 | `mt5/market_data/candles.py` | دریافت کندل |
| 3 | `mt5/market_data/ticks.py` | دریافت Tick |
| 4 | `mt5/market_data/validator.py` | اعتبارسنجی ورودی و خروجی |
| 5 | `mt5/market_data/adaptive_lookback.py` | مسئولیت محدود به قابلیت adaptive lookback |
| 6 | `mt5/market_watch/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 7 | `mt5/market_watch/symbols.py` | مسئولیت محدود به قابلیت symbols |
| 8 | `mt5/market_watch/quotes.py` | مسئولیت محدود به قابلیت quotes |
| 9 | `mt5/market_watch/statistics.py` | مسئولیت محدود به قابلیت statistics |
| 10 | `mt5/market_watch/tick_chart.py` | مسئولیت محدود به قابلیت tick chart |

### Batch 04 — dependency sequence 4

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `mt5/market_depth/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 2 | `mt5/market_depth/subscription.py` | مسئولیت محدود به قابلیت subscription |
| 3 | `mt5/market_depth/order_book.py` | مسئولیت محدود به قابلیت order book |
| 4 | `mt5/market_depth/depth_events.py` | مسئولیت محدود به قابلیت depth events |
| 5 | `mt5/indicators/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 6 | `mt5/indicators/registry.py` | مسئولیت محدود به قابلیت registry |
| 7 | `mt5/indicators/builtin.py` | مسئولیت محدود به قابلیت builtin |
| 8 | `mt5/indicators/custom.py` | مسئولیت محدود به قابلیت custom |
| 9 | `mt5/indicators/handles.py` | مسئولیت محدود به قابلیت handles |
| 10 | `mt5/indicators/values.py` | مسئولیت محدود به قابلیت values |

### Batch 05 — dependency sequence 5

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `mt5/chart_context/__init__.py` | مرز عمومی قرارداد زمینه چارت |
| 2 | `mt5/chart_context/active_chart.py` | شناسایی و مالکیت چارت فعال |
| 3 | `mt5/chart_context/chart_snapshot.py` | ساخت Snapshot سازگار از وضعیت چارت |
| 4 | `mt5/chart_context/visible_range.py` | خواندن محدوده زمانی و قیمتی قابل مشاهده |
| 5 | `mt5/chart_context/chart_events.py` | تبدیل تغییرات چارت به رویدادهای قراردادی |
| 6 | `mt5/chart_context/timeframe_context.py` | دریافت و اعتبارسنجی زمینه تایم‌فریم‌های مکمل از همان ترمینال |
| 7 | `mt5/chart_tools/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 8 | `mt5/chart_tools/chart_manager.py` | مسئولیت محدود به قابلیت chart manager |
| 9 | `mt5/chart_tools/chart_properties.py` | مسئولیت محدود به قابلیت chart properties |
| 10 | `mt5/chart_tools/templates.py` | مسئولیت محدود به قابلیت templates |

### Batch 06 — dependency sequence 6

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `mt5/chart_tools/profiles.py` | مسئولیت محدود به قابلیت profiles |
| 2 | `mt5/chart_tools/timeframes.py` | شناسه و نگاشت تایم‌فریم |
| 3 | `mt5/graphical_objects/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 4 | `mt5/graphical_objects/object_manager.py` | مسئولیت محدود به قابلیت object manager |
| 5 | `mt5/graphical_objects/lines.py` | مسئولیت محدود به قابلیت lines |
| 6 | `mt5/graphical_objects/channels.py` | مسئولیت محدود به قابلیت channels |
| 7 | `mt5/graphical_objects/fibonacci.py` | مسئولیت محدود به قابلیت fibonacci |
| 8 | `mt5/graphical_objects/gann.py` | مسئولیت محدود به قابلیت gann |
| 9 | `mt5/graphical_objects/elliott.py` | مسئولیت محدود به قابلیت elliott |
| 10 | `mt5/graphical_objects/shapes.py` | مسئولیت محدود به قابلیت shapes |

### Batch 07 — dependency sequence 7

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `mt5/graphical_objects/arrows.py` | مسئولیت محدود به قابلیت arrows |
| 2 | `mt5/graphical_objects/labels.py` | مسئولیت محدود به قابلیت labels |
| 3 | `mt5/economic_calendar/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 4 | `mt5/economic_calendar/events.py` | Envelope و قرارداد رویداد |
| 5 | `mt5/economic_calendar/currencies.py` | مسئولیت محدود به قابلیت currencies |
| 6 | `mt5/economic_calendar/importance.py` | مسئولیت محدود به قابلیت importance |
| 7 | `mt5/account_info/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 8 | `mt5/account_info/account.py` | مسئولیت محدود به قابلیت account |
| 9 | `mt5/account_info/permissions.py` | مسئولیت محدود به قابلیت permissions |
| 10 | `mt5/account_info/margin.py` | مسئولیت محدود به قابلیت margin |

### Batch 08 — dependency sequence 8

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `mt5/history/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 2 | `mt5/history/orders.py` | مسئولیت محدود به قابلیت orders |
| 3 | `mt5/history/deals.py` | مسئولیت محدود به قابلیت deals |
| 4 | `mt5/history/transactions.py` | مسئولیت محدود به قابلیت transactions |
| 5 | `mt5/terminal_bridge/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 6 | `mt5/terminal_bridge/bridge_client.py` | مسئولیت محدود به قابلیت bridge client |
| 7 | `mt5/terminal_bridge/event_receiver.py` | مسئولیت محدود به قابلیت event receiver |
| 8 | `mt5/terminal_bridge/chart_controller.py` | مسئولیت محدود به قابلیت chart controller |
| 9 | `mt5/terminal_bridge/indicator_controller.py` | مسئولیت محدود به قابلیت indicator controller |
| 10 | `mt5/terminal_bridge/object_controller.py` | مسئولیت محدود به قابلیت object controller |

### Batch 09 — dependency sequence 9

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `mql5/Experts/MT5IntelligenceBridge.mq5` | نقطه ورود Expert Advisor |
| 2 | `mql5/Experts/Modules/TerminalEvents.mqh` | مسئولیت محدود به قابلیت TerminalEvents |
| 3 | `mql5/Experts/Modules/ChartToolsBridge.mqh` | مسئولیت محدود به قابلیت ChartToolsBridge |
| 4 | `mql5/Experts/Modules/IndicatorBridge.mqh` | مسئولیت محدود به قابلیت IndicatorBridge |
| 5 | `mql5/Experts/Modules/ObjectBridge.mqh` | مسئولیت محدود به قابلیت ObjectBridge |
| 6 | `mql5/Include/Bridge.mqh` | مسئولیت محدود به قابلیت Bridge |
| 7 | `mql5/Include/ChartObjects.mqh` | مسئولیت محدود به قابلیت ChartObjects |
| 8 | `mql5/Include/TerminalEvents.mqh` | مسئولیت محدود به قابلیت TerminalEvents |
| 9 | `mql5/Include/IndicatorBridge.mqh` | مسئولیت محدود به قابلیت IndicatorBridge |
| 10 | `mql5/Include/ObjectBridge.mqh` | مسئولیت محدود به قابلیت ObjectBridge |

### Batch 10 — dependency sequence 10

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `mql5/Include/MarketDepthBridge.mqh` | مسئولیت محدود به قابلیت MarketDepthBridge |
| 2 | `analysis/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 3 | `analysis/common/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 4 | `analysis/common/atr.py` | مسئولیت محدود به قابلیت atr |
| 5 | `analysis/common/indicators.py` | مسئولیت محدود به قابلیت indicators |
| 6 | `analysis/swings/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 7 | `analysis/swings/pivots.py` | مسئولیت محدود به قابلیت pivots |
| 8 | `analysis/structure/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 9 | `analysis/structure/trend.py` | مسئولیت محدود به قابلیت trend |
| 10 | `analysis/structure/bos_choch.py` | مسئولیت محدود به قابلیت bos choch |

### Batch 11 — dependency sequence 11

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `analysis/levels/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 2 | `analysis/levels/clustering.py` | مسئولیت محدود به قابلیت clustering |
| 3 | `analysis/levels/touches.py` | مسئولیت محدود به قابلیت touches |
| 4 | `analysis/levels/zones.py` | مسئولیت محدود به قابلیت zones |
| 5 | `analysis/levels/breakouts.py` | مسئولیت محدود به قابلیت breakouts |
| 6 | `analysis/levels/reference_levels.py` | مسئولیت محدود به قابلیت reference levels |
| 7 | `analysis/trendlines/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 8 | `analysis/trendlines/trendline.py` | مسئولیت محدود به قابلیت trendline |
| 9 | `analysis/trendlines/channel.py` | مسئولیت محدود به قابلیت channel |
| 10 | `analysis/liquidity/__init__.py` | مرز بسته و API عمومی کنترل‌شده |

### Batch 12 — dependency sequence 12

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `analysis/liquidity/equal_levels.py` | مسئولیت محدود به قابلیت equal levels |
| 2 | `analysis/liquidity/sweeps.py` | مسئولیت محدود به قابلیت sweeps |
| 3 | `analysis/order_blocks/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 4 | `analysis/order_blocks/detector.py` | مسئولیت محدود به قابلیت detector |
| 5 | `analysis/fair_value_gaps/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 6 | `analysis/fair_value_gaps/detector.py` | مسئولیت محدود به قابلیت detector |
| 7 | `analysis/momentum/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 8 | `analysis/momentum/candle_strength.py` | مسئولیت محدود به قابلیت candle strength |
| 9 | `analysis/trend_strength/__init__.py` | مرز عمومی ارزیابی قدرت روند |
| 10 | `analysis/trend_strength/strength.py` | محاسبه شواهد قدرت روند |

### Batch 13 — dependency sequence 13

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `analysis/trend_strength/weakness.py` | تشخیص شواهد ضعف و فرسودگی روند |
| 2 | `analysis/trend_strength/classification.py` | طبقه‌بندی ضعیف، متوسط و قوی با دلایل |
| 3 | `analysis/multi_timeframe/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 4 | `analysis/multi_timeframe/alignment.py` | مسئولیت محدود به قابلیت alignment |
| 5 | `analysis/regime/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 6 | `analysis/regime/detector.py` | مسئولیت محدود به قابلیت detector |
| 7 | `analysis/regime/tool_selector.py` | مسئولیت محدود به قابلیت tool selector |
| 8 | `analysis/evidence/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 9 | `analysis/evidence/registry.py` | مسئولیت محدود به قابلیت registry |
| 10 | `analysis/evidence/graph.py` | مسئولیت محدود به قابلیت graph |

### Batch 14 — dependency sequence 14

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `analysis/evidence/provenance.py` | مسئولیت محدود به قابلیت provenance |
| 2 | `analysis/entry_exit/__init__.py` | مرز عمومی مدل‌سازی سناریوی ورود و خروج |
| 3 | `analysis/entry_exit/setup.py` | ساختاردهی شرایط و ناحیه ورود پیشنهادی |
| 4 | `analysis/entry_exit/invalidation.py` | تعریف شروط ابطال سناریو و حدضرر تحلیلی |
| 5 | `analysis/entry_exit/targets.py` | محاسبه اهداف وخروج‌های مرحله‌ای |
| 6 | `signals/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 7 | `signals/entry_paths.py` | مسئولیت محدود به قابلیت entry paths |
| 8 | `signals/scoring.py` | مسئولیت محدود به قابلیت scoring |
| 9 | `signals/late_entry.py` | مسئولیت محدود به قابلیت late entry |
| 10 | `signals/validation.py` | مسئولیت محدود به قابلیت validation |

### Batch 15 — dependency sequence 15

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `signals/engine.py` | مسئولیت محدود به قابلیت engine |
| 2 | `signals/lifecycle.py` | مسئولیت محدود به قابلیت lifecycle |
| 3 | `signals/decision_trace.py` | مسئولیت محدود به قابلیت decision trace |
| 4 | `signals/risk_levels.py` | تجمیع سطوح ریسک و حدضرر از خروجی تحلیل |
| 5 | `signals/exit_paths.py` | مدیریت مسیرهای خروج و خروج جزئی |
| 6 | `chart/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 7 | `chart/adapter.py` | مسئولیت محدود به قابلیت adapter |
| 8 | `chart/object_ids.py` | مسئولیت محدود به قابلیت object ids |
| 9 | `chart/layers.py` | مسئولیت محدود به قابلیت layers |
| 10 | `chart/drawing_plan.py` | تبدیل شواهد تحلیل به نقشه ترسیم مستقل از MT5 |

### Batch 16 — dependency sequence 16

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `chart/drawing_executor.py` | هماهنگ‌سازی اجرای نقشه از طریق آداپتور عمومی |
| 2 | `chart/annotation_manager.py` | چرخه عمر برچسب‌ها و توضیحات قابل مشاهده |
| 3 | `chart/chart_reconciliation.py` | تطبیق ترسیمات مورد انتظار با اشیای واقعی چارت |
| 4 | `chart/object_identity.py` | تولید شناسه پایدار و جلوگیری از ترسیم تکراری |
| 5 | `telegram/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 6 | `telegram/notifier.py` | مسئولیت محدود به قابلیت notifier |
| 7 | `telegram/formatter.py` | مسئولیت محدود به قابلیت formatter |
| 8 | `telegram/outbox.py` | مسئولیت محدود به قابلیت outbox |
| 9 | `telegram/reconciliation.py` | مسئولیت محدود به قابلیت reconciliation |
| 10 | `storage/__init__.py` | مرز بسته و API عمومی کنترل‌شده |

### Batch 17 — dependency sequence 17

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `storage/db.py` | مسئولیت محدود به قابلیت db |
| 2 | `storage/schema.sql` | ساختار پایگاه داده |
| 3 | `storage/repository.py` | مسئولیت محدود به قابلیت repository |
| 4 | `storage/checkpoints.py` | مسئولیت محدود به قابلیت checkpoints |
| 5 | `storage/integrity.py` | مسئولیت محدود به قابلیت integrity |
| 6 | `storage/migration_runner.py` | مسئولیت محدود به قابلیت migration runner |
| 7 | `storage/migrations/001_initial.sql` | مهاجرت اولیه پایگاه داده |
| 8 | `monitoring/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 9 | `monitoring/health.py` | مسئولیت محدود به قابلیت health |
| 10 | `monitoring/heartbeat.py` | مسئولیت محدود به قابلیت heartbeat |

### Batch 18 — dependency sequence 18

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `monitoring/logging_setup.py` | مسئولیت محدود به قابلیت logging setup |
| 2 | `monitoring/metrics.py` | مسئولیت محدود به قابلیت metrics |
| 3 | `monitoring/alerting.py` | مسئولیت محدود به قابلیت alerting |
| 4 | `monitoring/watchdog.py` | مسئولیت محدود به قابلیت watchdog |
| 5 | `backtesting/__init__.py` | مرز بسته و API عمومی کنترل‌شده |
| 6 | `backtesting/data_source.py` | مسئولیت محدود به قابلیت data source |
| 7 | `backtesting/replay.py` | مسئولیت محدود به قابلیت replay |
| 8 | `backtesting/costs.py` | مسئولیت محدود به قابلیت costs |
| 9 | `backtesting/walk_forward.py` | مسئولیت محدود به قابلیت walk forward |
| 10 | `backtesting/metrics.py` | مسئولیت محدود به قابلیت metrics |

### Batch 19 — dependency sequence 19

| Slot | Production file | Primary responsibility |
|---:|---|---|
| 1 | `backtesting/baseline_random.py` | مسئولیت محدود به قابلیت baseline random |
| 2 | `backtesting/report.py` | مسئولیت محدود به قابلیت report |
| 3 | `scripts/probe_mt5.py` | مسئولیت محدود به قابلیت probe mt5 |
| 4 | `scripts/probe_symbols.py` | مسئولیت محدود به قابلیت probe symbols |
| 5 | `scripts/probe_history.py` | مسئولیت محدود به قابلیت probe history |
| 6 | `scripts/probe_timezone.py` | مسئولیت محدود به قابلیت probe timezone |
| 7 | `scripts/probe_orders.py` | مسئولیت محدود به قابلیت probe orders |
| 8 | `scripts/run_live.py` | مسئولیت محدود به قابلیت run live |
| 9 | `scripts/run_backtest.py` | مسئولیت محدود به قابلیت run backtest |

## Required supporting files before Batch 01

These are not production-count files. They must be added to the tree and verified before Batch 01:
- `.python-version` — exact interpreter patch shared by local tooling and CI.
- `pyproject.toml` — Python `==3.13.17` target, dependency groups, lint/type/test settings; pin the MetaTrader5 wheel only after Windows install/import evidence.
- `.gitignore`, `.env.example`, `.github/workflows/ci.yml`.
- `docs/BRIDGE_PROTOCOL.md`, the Bridge envelope and command-payload schemas under `schemas/bridge/`, `docs/TEST_STRATEGY.md`, and machine-readable `docs/IMPLEMENTATION_STATUS.json`.
- `tools/check_architecture.py` and `tools/validate_manifest.py` as executable repository gates; `tests/test_bridge_schema.py` provides envelope conformance coverage.
- Test roots, contract/core/connection tests, file-header validation, dependency-boundary checks, and secret scanning.
- Chart-context contract tests: active chart identity, symbol/timeframe changes, visible range, stale/incomplete snapshots, and chart event ordering.
- Drawing contract tests: stable object identity, idempotent reconciliation, update/delete ownership, and no duplicate objects.
- Analysis tests for swing structure, trend strength/weakness, support/resistance, entry invalidation, stop and target levels.
- Windows terminal integration tests for native drawing and visible chart behavior. These cannot be replaced by mocks alone.

## Mandatory per-file metadata

Every Python production file must contain:
```python
"""
Project: MetaTrader-5.1
Module: <fully-qualified-module>
Module-Version: 0.1.0
Author: hasanzadeh
Python: 3.13.17 (project target; compatibility gate applies)

Responsibility:
    <one bounded responsibility>

Public API:
    <explicit public symbols>

Allowed Dependencies:
    <exact public modules/contracts>

Forbidden Dependencies:
    <explicit prohibited modules>

Inputs and Outputs:
    <typed inputs and outputs>

Side Effects:
    <none, or precisely described>

Failure Semantics:
    <typed errors/status and recovery ownership>

Tests:
    <test paths>
"""
```

MQL5 uses an equivalent leading block comment including protocol/compiler version. SQL uses leading SQL comments. The project version is authoritative.

## Per-file dependency inheritance

| File path prefix | Allowed dependencies | Forbidden dependencies |
|---|---|---|
| `core/**` | Standard library; Core public modules | All domain packages, MT5 SDK, network, database, Telegram, chart, scripts, tests |
| `mt5/**` | Standard library, Core contracts, official MetaTrader5 adapter dependency, own package | Analysis, signals, storage internals, Telegram, scripts, tests |
| `analysis/**` | Standard library, Core contracts, pure analysis public APIs | MT5 SDK/adapters, network, filesystem persistence, database, Telegram, chart, signals |
| `signals/**` | Core contracts, documented Analysis public APIs, own package | MT5 adapters, storage implementation, Telegram transport, chart rendering |
| `chart/**` | Core contracts, analysis/signal result DTOs, MT5 public chart/object adapter contracts | MT5 private internals, analysis algorithms, signal decisions, storage internals, Telegram |
| `telegram/**` | Core contracts, notification DTOs, approved signal presentation DTOs, Telegram SDK | MT5, analysis internals, signal engine internals, chart internals, storage internals |
| `storage/**` | Core persistence contracts, standard library, selected database driver, own package | Domain decision engines, MT5 SDK, Telegram, chart, monitoring internals |
| `monitoring/**` | Core status/event contracts, standard library, metrics/logging dependencies | Service lifecycle ownership, direct Telegram delivery, domain decision internals |
| `backtesting/**` | Core contracts, market-data public contracts, analysis/signal public APIs through explicit adapters | Live MT5 connection ownership, Telegram delivery, hidden duplicate live business rules |
| `mql5/**` | MQL5 standard library and approved bridge protocol declarations/includes | Python implementation, Python package internals, undocumented wire fields |
| `scripts/**` | Public APIs and composition dependencies | Private domain implementation imports; business logic ownership |
| `tests/**` | Public APIs and explicitly targeted internals of the unit under test; test utilities | Imports from production into tests; hidden test-to-test runtime coupling |

### Chart-analysis boundary rules

- `mt5.chart_context` owns acquisition of active-chart identity, symbol, timeframe, visible range, chart snapshot and chart-change events. It does not interpret market structure.
- `analysis` owns pure interpretation of supplied chart/market snapshots. It must not import MT5, call network APIs, draw objects, or mutate chart state.
- `analysis.trend_strength` owns measurable strength/weakness evidence and classification; no unexplained subjective score.
- `analysis.entry_exit` produces scenario levels and invalidation evidence; `signals` owns signal lifecycle and risk/exit decision aggregation.
- `chart` converts accepted analysis outputs into a deterministic drawing plan and reconciles stable object identities. It does not make market decisions.
- `mt5.graphical_objects` owns native MetaTrader object creation/update/deletion. `mt5.chart_tools` owns chart presentation settings and native chart controls.
- `mql5`/Bridge is the terminal-side execution path only where the Python package API cannot safely provide the required native chart operation. Protocol messages must be versioned and tested.
- All drawn items must carry stable identity, source evidence reference, chart/symbol/timeframe scope, lifecycle status and deterministic update/delete policy. Re-analysis must be idempotent.
- Historical confirmed annotations must not be silently rewritten as if they were known earlier. Provisional/live-bar annotations must be visibly distinguished from confirmed ones.

## Data-source policy

The live technical-analysis input is the selected MT5 chart as the primary visual context. For multi-timeframe analysis, additional bars/ticks may be requested only from the same connected MT5 terminal for the same instrument or an explicitly configured related instrument; each context must retain its own symbol/timeframe/source identity. No external market data source is permitted. No external market-data API, website, broker REST feed or third-party price feed may be used for live analysis. Any exception requires an explicit owner-approved ADR. Historical backtesting may use recorded/exported data only when its provenance is explicit and it is not silently mixed with live chart data. Economic-calendar data is not chart-price data and must be treated as a separate optional capability, never as an implicit market-analysis feed.

## Inventory and acceptance state

The inventory has 189 unique planned production files in 19 batches (18 full batches and a final batch of 9). The first ten remain the fixed Batch 01 listed above. All paths are planned, not implemented. A file becomes implemented only with non-placeholder code; tested only after focused tests pass; verified only after CI, dependency checks, contract tests and review evidence; merged only after the PR merge and post-merge main verification.


## Port and bridge sequencing decisions

- `mt5.chart_context` must declare a complete public ChartContextPort and its DTOs. It must not import `mt5.terminal_bridge`; concrete adapters are injected by the composition root. The module must fail closed with typed UNAVAILABLE when no live adapter is configured.
- `mt5.graphical_objects` must declare a complete native-object operation port and must never import chart presentation or analysis internals. Test fakes are test-only and cannot be registered as live adapters.
- `chart/object_ids.py` owns namespace, syntax, parsing and validation. `chart/object_identity.py` owns deterministic derivation from typed chart/symbol/timeframe/evidence/object-role inputs. Both remain separate and have separate tests.
- `docs/BRIDGE_PROTOCOL.md` defines the logical message contract. Before the concrete bridge batch, an owner-approved transport ADR and Windows proof of concept must specify transport, framing, peer authentication, key handling, endpoint lifecycle, timeout/backpressure and terminal allow-list configuration.
- MQL5 native socket support is restricted to Expert Advisors/scripts and requires explicit terminal allow-list configuration; therefore no transport is assumed merely because socket functions exist. The transport decision must be threat-modelled and tested.

## Actual Git inventory gate

The 189-path Manifest is the target inventory, not the current implementation tree. The accepted-batch register in `docs/IMPLEMENTATION_STATUS.json` is the authoritative cumulative implementation ledger. At every batch boundary, the production paths tracked by Git must equal exactly the union of all accepted batches. A future planned path being absent is normal; an unaccepted path being present is a failure. The README and Manifest target inventories must remain identical throughout.

## Final legacy regression and cleanup gate

Before final Stage 0 approval, inventory and execute all relevant legacy tests and review old scripts, docs, branches and PRs. Record purpose, SHA/ref, command, environment and result. Only after regression results are classified and all replacement coverage passes may confirmed obsolete temporary branches/artifacts be retired. Preserve main history, unique work, source evidence and audit records. Never delete a failing legacy test without first understanding and dispositioning its failure.
