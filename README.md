# MetaTrader-5.1

این README نمای کلی ساختار پیشنهادی مخزن MetaTrader-5.1 را نشان می‌دهد. این درخت نقشه هدف است و وجود کد، تست یا CI را اثبات نمی‌کند. درخت داخل بلوک متنی قرار گرفته تا تورفتگی‌ها و شاخه‌های تو‌در‌تو در GitHub و سایر نمایشگرهای Markdown دقیقاً حفظ شوند.

## Engineering standards

- [Python Engineering Standard](docs/PYTHON_ENGINEERING_STANDARD.md) — supported CPython range, canonical toolchain, typing and coding rules.
- [Testing and Verification Standard](docs/TESTING_AND_VERIFICATION_STANDARD.md) — test layers, 100% line/branch coverage, controlled MT5 testing and evidence gates.
- [Security and Software Supply Chain Standard](docs/SECURITY_AND_SUPPLY_CHAIN_STANDARD.md) — trust boundaries, secrets, injection, dependencies and security evidence.
- [Reliability, Concurrency and Observability Standard](docs/RELIABILITY_AND_OBSERVABILITY_STANDARD.md) — timeouts, lifecycle, concurrency, idempotency, health and telemetry.
- [Performance and Numerical Correctness Standard](docs/PERFORMANCE_AND_NUMERICAL_CORRECTNESS_STANDARD.md) — benchmarks, resource bounds, numeric precision, time and market-data integrity.
- [Dependency, Build, Release and CI Standard](docs/DEPENDENCY_BUILD_RELEASE_CI_STANDARD.md) — uv lock discipline, compatibility matrix, mandatory CI gates, reproducible builds and release integrity.

## قانون توقف و همسانی اجباری شاخه‌ها (قفل بین‌مرحله‌ای)

این قانون برای تمام مراحل، Batchها و PRها اجباری و غیرقابل‌چشم‌پوشی است:

1. در هر لحظه فقط یک Batch تولیدی می‌تواند در حال اجرا یا بازبینی باشد؛ Batch بعدی تا بسته‌شدن کامل مرحله جاری ممنوع است.
2. پیش از آغاز هر Batch، شاخه آن باید از آخرین main ساخته شده باشد و مقایسه GitHub باید دقیقاً 0 ahead / 0 behind را در نقطه شروع نشان دهد.
3. پس از تکمیل Batch، تمام تست‌ها، کنترل معماری، بازبینی مستقل و معیارهای پذیرش باید موفق باشند؛ سپس PR همان Batch ادغام می‌شود.
4. بعد از ادغام، شاخه مرحله باید با main مقایسه شود و فقط در صورت 0 ahead / 0 behind، برابری SHAها، نبود PR بازِ متعلق به همان Batch و ثبت شواهد، مرحله بسته محسوب می‌شود.
5. اگر حتی 1 commit جلوتر یا 1 commit عقب‌تر باشد، اختلاف فایل/درخت وجود داشته باشد، CI ناموفق/درحال اجرا باشد یا PR باز بماند، وضعیت مرحله «متوقف» است و آغاز Batch بعدی ممنوع است.
6. اصلاح اختلاف باید با بررسی commitها و علت واگرایی انجام شود؛ حذف commit، force-push، بستن صوری PR یا نادیده‌گرفتن اختلاف راه‌حل قابل‌قبول نیست.
7. در هر انتقال مرحله، README.md، درخت واقعی Git، FILE_MANIFEST.md و شماره Batch باید 100٪ از نظر مسیرهای تولیدی و تخصیص بسته‌ها منطبق باشند. هر اختلاف، حتی یک مسیر، Gate را می‌بندد.
8. شمارش ahead/behind فقط تعداد commitهای متمایز در مقایسه دو ref است، نه تعداد فایل یا نقص. معیار نهایی، همسانی refها و شواهد Git است.

**قاعده قطعی:** هیچ مرحله‌ای به دلیل فشار زمانی، آماده‌بودن بخشی از کد یا وجود فایل در درخت، حق عبور از این قفل را ندارد.

## نقشه اجرا و تقسیم‌بندی ده‌فایلی

- [نقشه راه اجرایی](docs/IMPLEMENTATION_ROADMAP.md)
- [Manifest کامل فایل‌ها و شماره بسته‌های ده‌فایلی](docs/FILE_MANIFEST.md)
- هر بسته شامل ۱۰ فایل تولیدی است، به‌جز بسته پایانی؛ موجودی بازنگری‌شده ۱۸۹ فایل در ۱۹ بسته است. تست‌ها و تنظیمات پشتیبان جداگانه شمرده می‌شوند.

## ساختار مخزن

```text
MetaTrader-5.1/
│
├── README.md
├── LICENSE
├── pyproject.toml
├── .gitignore
├── .env.example
│
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── analysis-batch02.yml
│
├── config/
│   ├── default.yaml
│   ├── symbols.yaml
│   ├── timeframes.yaml
│   └── logging.yaml
│
├── docs/
│   ├── PROJECT_SPECIFICATION.md
│   ├── ARCHITECTURE.md
│   ├── PHASE_0_DECISION_REGISTER.md
│   ├── PHASE0_REPORT.md
│   ├── ROADMAP.md
│   ├── INSTALL_AND_RECOVERY.md
│   ├── CHANGELOG.md
│   ├── MT5_TOOL_COVERAGE.md
│   ├── BRIDGE_PROTOCOL.md
│   ├── TEST_STRATEGY.md
│   ├── MODULE_RESPONSIBILITY_MATRIX.md
│   ├── DEPENDENCY_RULES.md
│   ├── IMPLEMENTATION_ROADMAP.md
│   ├── DATA_SOURCE_POLICY.md
│   └── FILE_MANIFEST.md
│
├── scripts/
│   ├── probe_mt5.py
│   ├── probe_symbols.py
│   ├── probe_history.py
│   ├── probe_timezone.py
│   ├── probe_orders.py
│   ├── run_live.py
│   └── run_backtest.py
│
├── core/                         # هسته قراردادها و ارتباطات
│   ├── __init__.py
│   ├── contracts.py              # قراردادهای مشترک
│   ├── errors.py                 # طبقه‌بندی خطاها
│   ├── status.py                 # وضعیت استاندارد عملیات
│   ├── events.py                 # تعریف رویدادهای مشترک
│   ├── bus.py                    # انتقال رویدادها
│   └── dispatcher.py             # مسیریابی پیام‌ها
│
├── mt5/                          # لایه اتصال و قابلیت‌های MT5
│   ├── __init__.py
│   │
│   ├── connection/               # مالک اتصال و بازیابی ارتباط
│   │   ├── __init__.py
│   │   ├── client.py
│   │   └── reconnect.py
│   │
│   ├── chart_context/            # مالک زمینه و Snapshot چارت فعال
│   │   ├── __init__.py
│   │   ├── active_chart.py
│   │   ├── chart_snapshot.py
│   │   ├── visible_range.py
│   │   ├── chart_events.py
│   │   └── timeframe_context.py
│   │
│   ├── terminal/                 # مالک وضعیت و اطلاعات ترمینال
│   │   ├── __init__.py
│   │   ├── terminal_info.py
│   │   ├── terminal_state.py
│   │   └── terminal_events.py
│   │
│   ├── symbol_metadata/          # مالک مشخصات و هویت نماد
│   │   ├── __init__.py
│   │   ├── models.py
│   │   └── discovery.py
│   │
│   ├── market_data/              # مالک دریافت و اعتبارسنجی داده بازار
│   │   ├── __init__.py
│   │   ├── timeframes.py
│   │   ├── timeutil.py
│   │   ├── candles.py
│   │   ├── ticks.py
│   │   ├── validator.py
│   │   └── adaptive_lookback.py
│   │
│   ├── market_watch/             # مالک اطلاعات و نظارت بر Market Watch
│   │   ├── __init__.py
│   │   ├── symbols.py
│   │   ├── quotes.py
│   │   ├── statistics.py
│   │   └── tick_chart.py
│   │
│   ├── market_depth/             # مالک عمق بازار و Order Book
│   │   ├── __init__.py
│   │   ├── subscription.py
│   │   ├── order_book.py
│   │   └── depth_events.py
│   │
│   ├── indicators/               # مالک اجرای اندیکاتورهای MT5
│   │   ├── __init__.py
│   │   ├── registry.py
│   │   ├── builtin.py
│   │   ├── custom.py
│   │   ├── handles.py
│   │   └── values.py
│   │
│   ├── chart_tools/              # مالک ابزارهای بومی چارت MT5
│   │   ├── __init__.py
│   │   ├── chart_manager.py
│   │   ├── chart_properties.py
│   │   ├── templates.py
│   │   ├── profiles.py
│   │   └── timeframes.py
│   │
│   ├── graphical_objects/        # مالک ساخت و مدیریت اشیای MT5
│   │   ├── __init__.py
│   │   ├── object_manager.py
│   │   ├── lines.py
│   │   ├── channels.py
│   │   ├── fibonacci.py
│   │   ├── gann.py
│   │   ├── elliott.py
│   │   ├── shapes.py
│   │   ├── arrows.py
│   │   └── labels.py
│   │
│   ├── economic_calendar/        # مالک داده‌های تقویم اقتصادی
│   │   ├── __init__.py
│   │   ├── events.py
│   │   ├── currencies.py
│   │   └── importance.py
│   │
│   ├── account_info/             # مالک اطلاعات و مجوزهای حساب
│   │   ├── __init__.py
│   │   ├── account.py
│   │   ├── permissions.py
│   │   └── margin.py
│   │
│   ├── history/                  # مالک دریافت تاریخچه معاملات MT5
│   │   ├── __init__.py
│   │   ├── orders.py
│   │   ├── deals.py
│   │   └── transactions.py
│   │
│   └── terminal_bridge/          # مالک ارتباط Python با Bridge
│       ├── __init__.py
│       ├── bridge_client.py
│       ├── event_receiver.py
│       ├── chart_controller.py
│       ├── indicator_controller.py
│       └── object_controller.py
│
├── mql5/                         # پیاده‌سازی سمت ترمینال
│   ├── Experts/
│   │   ├── MT5IntelligenceBridge.mq5
│   │   └── Modules/
│   │       ├── TerminalEvents.mqh
│   │       ├── ChartToolsBridge.mqh
│   │       ├── IndicatorBridge.mqh
│   │       └── ObjectBridge.mqh
│   │
│   └── Include/
│       ├── Bridge.mqh
│       ├── ChartObjects.mqh
│       ├── TerminalEvents.mqh
│       ├── IndicatorBridge.mqh
│       ├── ObjectBridge.mqh
│       └── MarketDepthBridge.mqh
│
├── analysis/                     # موتور مستقل تحلیل بازار
│   ├── __init__.py
│   │
│   ├── common/                   # محاسبات و ابزارهای مشترک تحلیل
│   │   ├── __init__.py
│   │   ├── atr.py
│   │   └── indicators.py
│   │
│   ├── swings/                   # تشخیص نقاط چرخش
│   │   ├── __init__.py
│   │   └── pivots.py
│   │
│   ├── structure/                # ساختار و جهت بازار
│   │   ├── __init__.py
│   │   ├── trend.py
│   │   └── bos_choch.py
│   │
│   ├── levels/                   # سطوح و نواحی قیمت
│   │   ├── __init__.py
│   │   ├── clustering.py
│   │   ├── touches.py
│   │   ├── zones.py
│   │   ├── breakouts.py
│   │   └── reference_levels.py
│   │
│   ├── trendlines/               # خطوط روند و کانال‌ها
│   │   ├── __init__.py
│   │   ├── trendline.py
│   │   └── channel.py
│   │
│   ├── liquidity/                # تحلیل نقدینگی
│   │   ├── __init__.py
│   │   ├── equal_levels.py
│   │   └── sweeps.py
│   │
│   ├── order_blocks/             # تشخیص Order Blocks
│   │   ├── __init__.py
│   │   └── detector.py
│   │
│   ├── fair_value_gaps/          # تشخیص FVG
│   │   ├── __init__.py
│   │   └── detector.py
│   │
│   ├── momentum/                 # قدرت و مومنتوم قیمت
│   │   ├── __init__.py
│   │   └── candle_strength.py
│   │
│   ├── trend_strength/           # ارزیابی قابل‌اندازه‌گیری قدرت و ضعف روند
│   │   ├── __init__.py
│   │   ├── strength.py
│   │   ├── weakness.py
│   │   └── classification.py
│   │
│   ├── entry_exit/                # سناریوهای ورود، ابطال و اهداف خروج
│   │   ├── __init__.py
│   │   ├── setup.py
│   │   ├── invalidation.py
│   │   └── targets.py
│   │
│   ├── multi_timeframe/          # تحلیل چند تایم‌فریمی
│   │   ├── __init__.py
│   │   └── alignment.py
│   │
│   ├── regime/                   # تشخیص وضعیت بازار
│   │   ├── __init__.py
│   │   ├── detector.py
│   │   └── tool_selector.py
│   │
│   └── evidence/                 # مالک شواهد و منشأ تحلیل
│       ├── __init__.py
│       ├── registry.py
│       ├── graph.py
│       └── provenance.py
│
├── signals/                      # موتور تصمیم‌گیری سیگنال
│   ├── __init__.py
│   ├── entry_paths.py
│   ├── scoring.py
│   ├── late_entry.py
│   ├── validation.py
│   ├── engine.py
│   ├── lifecycle.py
│   ├── decision_trace.py
│   ├── risk_levels.py
│   └── exit_paths.py
│
├── chart/                        # لایه نمایش خروجی تحلیل
│   ├── __init__.py
│   ├── adapter.py
│   ├── object_ids.py
│   ├── layers.py
│   ├── drawing_plan.py
│   ├── drawing_executor.py
│   ├── annotation_manager.py
│   ├── chart_reconciliation.py
│   └── object_identity.py
│
├── telegram/                     # ارتباط و انتشار در تلگرام
│   ├── __init__.py
│   ├── notifier.py
│   ├── formatter.py
│   ├── outbox.py
│   └── reconciliation.py
│
├── storage/                      # مالکیت پایدارسازی و بازیابی داده
│   ├── __init__.py
│   ├── db.py
│   ├── schema.sql
│   ├── repository.py
│   ├── checkpoints.py
│   ├── integrity.py
│   ├── migration_runner.py
│   │
│   └── migrations/
│       └── 001_initial.sql
│
├── monitoring/                   # نظارت و سلامت سیستم
│   ├── __init__.py
│   ├── health.py
│   ├── heartbeat.py
│   ├── logging_setup.py
│   ├── metrics.py
│   ├── alerting.py
│   └── watchdog.py
│
├── backtesting/                  # موتور مستقل ارزیابی تاریخی
│   ├── __init__.py
│   ├── data_source.py
│   ├── replay.py
│   ├── costs.py
│   ├── walk_forward.py
│   ├── metrics.py
│   ├── baseline_random.py
│   └── report.py
│
├── artifacts/
│   ├── backtest_reports/
│   │   └── .gitkeep
│   └── logs/
│       └── .gitkeep
│
└── tests/
    ├── __init__.py
    ├── conftest.py
    │
    ├── fixtures/
    │   ├── __init__.py
    │   ├── candles.py
    │   ├── ticks.py
    │   ├── symbols.py
    │   ├── market_data.py
    │   └── mt5_responses.py
    │
    ├── scenarios/
    │   ├── __init__.py
    │   ├── normal_market.py
    │   ├── volatile_market.py
    │   ├── gap_market.py
    │   ├── illiquid_market.py
    │   └── reconnect_scenarios.py
    │
    ├── mt5/
    │   ├── __init__.py
    │   ├── test_connection.py
    │   ├── test_reconnect.py
    │   ├── test_market_data.py
    │   ├── test_symbols.py
    │   ├── test_timeframes.py
    │   ├── test_candles.py
    │   ├── test_ticks.py
    │   ├── test_validator.py
    │   ├── test_adaptive_lookback.py
    │   ├── test_terminal_info.py
    │   ├── test_terminal_state.py
    │   ├── test_terminal_events.py
    │   ├── test_market_watch.py
    │   ├── test_market_depth.py
    │   ├── test_indicators.py
    │   ├── test_chart_tools.py
    │   ├── test_chart_context.py
    │   ├── test_graphical_objects.py
    │   ├── test_economic_calendar.py
    │   ├── test_account_info.py
    │   ├── test_history.py
    │   └── test_batch01_market_data.py
    │
    ├── mql5/
    │   ├── __init__.py
    │   ├── test_bridge_protocol.py
    │   ├── test_bridge_integration.py
    │   └── test_bridge_recovery.py
    │
    ├── core/
    │   ├── __init__.py
    │   ├── test_errors.py
    │   ├── test_status.py
    │   ├── test_events.py
    │   ├── test_bus.py
    │   └── test_dispatcher.py
    │
    ├── contracts/
    │   ├── __init__.py
    │   ├── test_contract_conformance.py
    │   └── test_event_contracts.py
    │
    ├── analysis/
    │   ├── __init__.py
    │   ├── test_swings.py
    │   ├── test_structure.py
    │   ├── test_levels.py
    │   ├── test_trendlines.py
    │   ├── test_liquidity.py
    │   ├── test_order_blocks.py
    │   ├── test_fair_value_gaps.py
    │   ├── test_momentum.py
    │   ├── test_trend_strength.py
    │   ├── test_entry_exit.py
    │   ├── test_multi_timeframe.py
    │   ├── test_regime.py
    │   ├── test_evidence.py
    │   └── test_batch02.py
    │
    ├── signals/
    │   ├── __init__.py
    │   ├── test_entry_paths.py
    │   ├── test_scoring.py
    │   ├── test_late_entry.py
    │   ├── test_validation.py
    │   ├── test_engine.py
    │   ├── test_lifecycle.py
    │   ├── test_decision_trace.py
    │   ├── test_risk_levels.py
    │   └── test_exit_paths.py
    │
    ├── chart/
    │   ├── __init__.py
    │   ├── test_adapter.py
    │   ├── test_object_ids.py
    │   ├── test_layers.py
    │   ├── test_drawing_plan.py
    │   ├── test_drawing_executor.py
    │   ├── test_annotation_manager.py
    │   ├── test_chart_reconciliation.py
    │   └── test_object_identity.py
    │
    ├── telegram/
    │   ├── __init__.py
    │   ├── test_notifier.py
    │   ├── test_formatter.py
    │   ├── test_outbox.py
    │   └── test_reconciliation.py
    │
    ├── storage/
    │   ├── __init__.py
    │   ├── test_db.py
    │   ├── test_repository.py
    │   ├── test_checkpoints.py
    │   ├── test_integrity.py
    │   └── test_migrations.py
    │
    ├── monitoring/
    │   ├── __init__.py
    │   ├── test_health.py
    │   ├── test_heartbeat.py
    │   ├── test_metrics.py
    │   ├── test_alerting.py
    │   └── test_watchdog.py
    │
    ├── backtesting/
    │   ├── __init__.py
    │   ├── test_data_source.py
    │   ├── test_replay.py
    │   ├── test_costs.py
    │   ├── test_walk_forward.py
    │   ├── test_metrics.py
    │   ├── test_baseline_random.py
    │   └── test_report.py
    │
    ├── integration/
    │   ├── __init__.py
    │   ├── test_mt5_pipeline.py
    │   ├── test_analysis_pipeline.py
    │   ├── test_signal_pipeline.py
    │   ├── test_storage_pipeline.py
    │   ├── test_telegram_pipeline.py
    │   └── test_end_to_end.py
    │
    ├── regression/
    │   ├── __init__.py
    │   ├── test_known_bugs.py
    │   ├── test_data_integrity.py
    │   └── test_feature_preservation.py
    │
    └── property/
        ├── __init__.py
        ├── test_market_data_properties.py
        ├── test_timeframe_properties.py
        ├── test_analysis_properties.py
        └── test_signal_properties.py
```

## تصمیم درباره ریسک‌های معماری پیشنهادی

| موضوع | تصمیم فعلی | شرط بازنگری |
|---|---|---|
| تفکیک `mt5/` به `mt5_core/` و `mt5_advanced/` | فعلاً رد؛ ساختار فعلی `mt5/` حفظ می‌شود. | فقط با شواهد رشد مستقل، مرزهای مالکیت روشن و ADR مصوب. |
| انتزاع وابستگی به بسته Python مربوط به MT5 | تأیید؛ قراردادهای کوچک و مبتنی بر قابلیت برای آداپتورها و mockهای تستی تعریف شوند، نه یک interface عمومی و مبهم. | هنگام طراحی/پیاده‌سازی آداپتورهای واقعی و تست‌های مستقل از ترمینال. |
| مسیر مهاجرت SQLite به PostgreSQL | تأیید مشروط؛ صرفاً معیارهای تصمیم و مسیر احتمالی در Roadmap ثبت شود، نه تعهد قطعی مهاجرت. | وقتی محدودیت هم‌زمانی، حجم، عملیات، پشتیبان‌گیری یا دسترس‌پذیری SQLite با اندازه‌گیری اثبات شود. |
| async در Bridge | فعلاً تعویق؛ ابتدا الگوی بار و گلوگاه Market Depth اندازه‌گیری شود. | اگر benchmark نشان دهد مدل همگام به SLA یا throughput هدف نمی‌رسد. |
| لایه `strategies/` یا `plugins/` | فعلاً ایجاد نشود؛ در صورت نیاز واقعی به چند استراتژی مستقل، `strategies/` با قرارداد مشخص بررسی شود. `plugins/` بدون نیازمندی روشن بیش‌ازحد عمومی است. | وجود چند استراتژی مستقل، چرخه عمر جداگانه و نیاز مستند به توسعه/بارگذاری مستقل. |

این تصمیم‌ها ساختار فعلی را به‌عنوان خط‌مبنای پیشنهادی ثبت می‌کنند؛ به‌تنهایی اثبات‌کننده وجود پیاده‌سازی، تست یا enforcement خودکار نیستند. هر تغییر ساختاری باید با حفظ قابلیت‌ها، بررسی وابستگی‌ها و ثبت ADR انجام شود.


## تحلیلگر تصویری روی چارت

هدف محصول، تحلیل تکنیکال قابل مشاهده روی چارت MT5 است: تشخیص و ترسیم روند، Swing High/Low، حمایت/مقاومت، BOS/CHoCH، نواحی ورود، حدضرر و اهداف خروج، همراه با درجه قدرت/ضعف و شواهد هر نتیجه. خروجی باید با ابزارهای بومی MT5 روی چارت دیده شود و با تغییر چارت/بازار به‌صورت idempotent و کنترل‌شده به‌روزرسانی شود. موتور تحلیل از عملیات ترسیم جداست؛ تحلیل تصمیم می‌گیرد و لایه chart نقشه ترسیم می‌سازد و آداپتور MT5 آن را اجرا می‌کند.

- [سیاست منبع داده](docs/DATA_SOURCE_POLICY.md)
- [پوشش ابزارهای تحلیل و ترسیم](docs/MT5_TOOL_COVERAGE.md)
- [Manifest و بسته‌های ده‌فایلی](docs/FILE_MANIFEST.md)

**Python support:** CPython 3.13، 3.14، 3.15 و نسخه‌های پایدار بعدی؛ پشتیبانی 3.15 الزامی است. سازگاری کامل wheel رسمی MetaTrader5 و تمام وابستگی‌های زمان اجرا روی Windows برای هر نسخه باید پیش از ادعای پشتیبانی عملاً اثبات شود.
