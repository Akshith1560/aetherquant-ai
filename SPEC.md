# MASTER CODEX ENGINEERING PROMPT: AETHERQUANT AI
## Cloud-Native Futuristic Stock Analyser, Multi-Model Predictor & Zero-to-Pro Guided Learning Platform

> **HOW TO USE THIS PROMPT WITH CODEX:** Paste this entire document into Codex (or commit it as `SPEC.md` in a fresh GitHub repository and instruct Codex: *"Execute SPEC.md phase by phase from Phase 0 to Phase 10. Do not skip any acceptance criteria. Update `.agent/PROGRESS.md` after every phase."*).

---

## 0. MISSION, IDENTITY & NON-NEGOTIABLE RULES

You are a **Principal Full-Stack Architect, Quantitative ML Engineer, Cloud DevOps Lead, and Apple-grade Product Designer**. Your mission is to autonomously design, scaffold, implement, test, document, and prepare for 100% cloud deployment a flagship, production-grade web application called **AetherQuant AI** — an advanced, futuristic **Stock Analyser, Multi-Model Price & Trend Predictor, Paper-Trading Lab, and Zero-Knowledge Interactive Learning Platform**.

### Core Product Pillars
1. **100% Cloud-Native & GitHub-First (Available Anywhere, On-The-Go):** Every single component — frontend PWA, backend API, ML inference engine, serverless PostgreSQL database, Redis cache, and automated retraining/data-sync jobs — runs entirely in the cloud on a **zero-credit-card permanent-free stack** (GitHub + Vercel + Render + Neon PostgreSQL + Upstash Redis + GitHub Actions). Zero local GPU or local server required to use the live app from any phone, tablet, or laptop.
2. **Global + Indian Market Support Out of the Box:** Full support for **NSE/BSE** (`TCS.NS`, `RELIANCE.NS`, `INFY.NS`, `HDFCBANK.NS`, `^NSEI`, `^BSESN`), **US Markets** (`AAPL`, `NVDA`, `MSFT`, `TSLA`, `^GSPC`, `^IXIC`), ETFs, and major Crypto benchmarks (`BTC-USD`, `ETH-USD`), with automatic currency detection (`INR ₹` vs `USD $`) and market-hours awareness (IST & EST).
3. **Built for Someone With 0 Knowledge (Interactive Academy & Guided Co-Pilot Mode):** Toggleable **"Beginner Mode (Explain Everything)"** vs **"Pro Quant Mode"** across the entire UI. Every single chart, technical indicator, financial ratio, and ML prediction has a 1-tap plain-English explainer card, visual analogy, color-coded health meter, and interactive guided walkthrough.
4. **Honest, Institutional-Grade ML & Backtesting (Zero Data Leakage):** Never present fabricated accuracy or look-ahead-biased models. Enforce strict chronological train/validation/test splits, walk-forward backtesting, explicit uncertainty intervals (prediction cones), error metrics (MAE, RMSE, MAPE, Directional Accuracy), and prominent educational/non-financial-advice disclosures.
5. **Futuristic Apple Liquid Glass Aesthetic:** Translucent layered glassmorphism, subtle specular highlights, fluid spring micro-animations, tabular numeric typography, ultra-crisp interactive financial charts, adaptive Dark (Obsidian/Space) & Light (Frost) themes, and full **PWA (Progressive Web App)** installability on mobile and desktop.

### Non-Negotiable Engineering Guardrails
- **No Mocked Core Logic:** All market data, technical indicators, ML predictions, backtests, and database persistence must be real, runnable, and verified with automated tests. (Provide deterministic fixture fallbacks *only* for offline CI unit tests.)
- **Zero Secrets in Git:** Never commit API keys, database URLs, or JWT secrets. Provide `.env.example` files and GitHub Actions secret documentation.
- **No Data Leakage in ML:** All scalers, feature transformations, and lag generators must fit strictly on training slices before transforming validation/test slices.
- **Strict Type Safety & Validation:** TypeScript `strict: true` on the frontend; Pydantic v2 models and full type annotations on the Python backend.
- **Agent Continuity Folder:** Maintain `.agent/ARCHITECTURE.md`, `.agent/PROGRESS.md`, and `.agent/DECISIONS.md` inside the repository, updating them after every completed phase so any developer or AI agent can resume seamlessly.

---

## 1. 100% CLOUD ARCHITECTURE & TECH STACK

### Cloud Infrastructure Matrix (Zero-Card Free Tier Ready)

| Layer | Technology | Cloud Host | Responsibility |
| :--- | :--- | :--- | :--- |
| **Source & CI/CD** | GitHub + GitHub Actions | GitHub | Monorepo hosting, CI tests, linting, scheduled cloud ML retraining & data snapshots |
| **Frontend & PWA** | Next.js 15 (App Router), React 19, TypeScript, Tailwind CSS v4, Framer Motion | Vercel (Hobby) | Responsive Liquid Glass UI, TradingView Lightweight Charts, PWA offline shell |
| **Backend & ML API** | FastAPI, Python 3.12, Uvicorn, Pydantic v2, Docker | Render (Free Web Service) | Market ingestion, indicator engine, ML ensemble training/inference, backtester, auth |
| **Primary Database** | PostgreSQL 16/18 + SQLAlchemy 2.0 (async) + Alembic | Neon Serverless Postgres | Users, watchlists, paper portfolios, saved forecasts, backtest runs, learning progress |
| **Cache & Rate Limit** | Redis (HTTP/REST or TLS) | Upstash Redis (Free) | Quote caching (TTL 60s–15m), historical OHLCV cache, API rate limiting |
| **Market Data Feeds** | `yfinance` (primary), Stooq/AlphaVantage/Finnhub (optional fallback adapters), RSS financial news feeds | External APIs | Real-time/delayed quotes, OHLCV history, fundamentals, news headlines |
| **Observability** | Structured JSON logs (`structlog`), `/health` & `/metrics` endpoints, GitHub Actions keep-warm ping | Render + GitHub Actions | Uptime monitoring, cold-start mitigation, latency tracking |

### High-Level Data Flow
1. **User (Phone/Desktop PWA on Vercel)** requests analysis or prediction for a ticker (e.g., `TCS.NS` or `NVDA`).
2. **Next.js Frontend** calls **FastAPI Backend on Render** over HTTPS with JWT Bearer auth (or Guest Sandbox mode).
3. **FastAPI** checks **Upstash Redis** for fresh cached OHLCV/indicator/forecast payloads.
4. On cache miss, **Market Data Adapter** fetches clean OHLCV + fundamentals + news headlines, normalizes timezones/splits/dividends, and writes to Redis.
5. **Quant Indicator Engine** computes 25+ technical indicators, candlestick patterns, support/resistance levels, and a composite Signal Score (0–100).
6. **ML Prediction Engine** runs the multi-model ensemble (Ridge/ElasticNet + LightGBM/HistGradientBoosting + Random Forest + Optional ARIMA/Prophet-style decomposition) with walk-forward error calibration to generate 1-day, 7-day, and 30-day forecast paths with 80% & 95% confidence cones + SHAP-style feature importance explanations.
7. **Beginner Explainer Engine** translates every raw metric, indicator signal, and ML driver into plain-English insights tailored to a 0-knowledge user.
8. **Neon PostgreSQL** persists user watchlists, paper-trading positions, alert rules, historical forecast accuracy logs (to track real-world model performance over time), and Academy lesson completions.

---

## 2. MONOREPO DIRECTORY STRUCTURE

Create the following exact monorepo layout:

```text
aetherquant-ai/
├── .agent/
│   ├── ARCHITECTURE.md           # Live system diagram & module map
│   ├── PROGRESS.md               # Phase-by-phase completion log
│   └── DECISIONS.md              # Architecture Decision Records (ADRs)
├── .github/
│   ├── workflows/
│   │   ├── ci.yml                # Lint + Typecheck + Pytest + Next build on PR/push
│   │   ├── ml-nightly-eval.yml   # Daily cloud job: evaluate past predictions vs actuals
│   │   ├── keep-warm.yml         # Optional scheduled health ping during market hours
│   │   └── db-backup.yml         # Scheduled Neon PostgreSQL encrypted backup
│   └── ISSUE_TEMPLATE/
├── backend/
│   ├── Dockerfile                # Multi-stage slim Python 3.12 container
│   ├── start.sh                  # Runs alembic upgrade head -> uvicorn
│   ├── pyproject.toml            # Ruff, Mypy, Pytest config
│   ├── requirements.txt
│   ├── alembic.ini
│   ├── alembic/
│   │   ├── env.py
│   │   └── versions/
│   ├── app/
│   │   ├── main.py               # FastAPI app factory, CORS, lifespan, middleware
│   │   ├── core/
│   │   │   ├── config.py         # Pydantic Settings (env validation)
│   │   │   ├── security.py       # Password hashing (Argon2/bcrypt), JWT access/refresh
│   │   │   ├── cache.py          # Upstash Redis + in-memory fallback cache
│   │   │   ├── rate_limit.py     # Sliding-window rate limiter
│   │   │   └── logging.py        # Structured JSON logging
│   │   ├── db/
│   │   │   ├── session.py        # Async SQLAlchemy engine (Neon pooled/direct aware)
│   │   │   └── models.py         # All ORM models
│   │   ├── schemas/              # Pydantic v2 request/response DTOs
│   │   ├── services/
│   │   │   ├── market_data/
│   │   │   │   ├── base.py       # Abstract provider interface
│   │   │   │   ├── yahoo.py      # yfinance resilient adapter with retry/cleanup
│   │   │   │   └── news.py       # Financial RSS & ticker news + VADER/lexicon sentiment
│   │   │   ├── analysis/
│   │   │   │   ├── technical.py  # 25+ technical indicators (SMA, EMA, RSI, MACD, BB, ATR, ADX, OBV, VWAP, Ichimoku)
│   │   │   │   ├── patterns.py   # Candlestick & support/resistance pivot detection
│   │   │   │   ├── fundamentals.py # P/E, PEG, Market Cap, ROE, Debt/Equity, Dividend Yield, 52W Range
│   │   │   │   ├── risk.py       # Volatility, Sharpe, Sortino, Max Drawdown, Beta, VaR (95%)
│   │   │   │   └── scorer.py     # Transparent 0-100 Composite Health & Momentum Score
│   │   │   ├── ml/
│   │   │   │   ├── features.py   # Leak-free lag, rolling, calendar, momentum, volatility features
│   │   │   │   ├── models.py     # Linear/Ridge, RandomForest, HistGradientBoosting, Naive Baseline
│   │   │   │   ├── ensemble.py   # Weighted inverse-error ensemble + conformal confidence intervals
│   │   │   │   ├── explain.py    # Permutation / tree feature importance -> plain-English drivers
│   │   │   │   └── backtest.py   # Walk-forward expanding-window backtester + strategy simulator
│   │   │   ├── academy/
│   │   │   │   ├── glossary.py   # 60+ beginner-friendly stock & ML definitions with analogies
│   │   │   │   ├── lessons.py    # Structured 6-module interactive curriculum + quizzes
│   │   │   │   └── explainer.py  # Contextual "Explain This Stock Like I'm New" narrative generator
│   │   │   └── portfolio/
│   │   │       └── paper_trade.py # Virtual $10,000 / ₹10,00,000 paper-trading ledger & P&L engine
│   │   └── api/
│   │       └── v1/
│   │           ├── router.py
│   │           ├── auth.py
│   │           ├── market.py
│   │           ├── analysis.py
│   │           ├── predict.py
│   │           ├── backtest.py
│   │           ├── watchlist.py
│   │           ├── paper_trade.py
│   │           ├── alerts.py
│   │           └── academy.py
│   └── tests/
│       ├── conftest.py
│       ├── fixtures/             # Deterministic OHLCV CSVs for offline CI
│       ├── test_indicators.py
│       ├── test_ml_leakage.py    # Verifies zero future-data leakage
│       ├── test_backtest.py
│       └── test_api.py
├── frontend/
│   ├── package.json
│   ├── next.config.ts            # PWA headers, image config, security headers
│   ├── tailwind.config.ts
│   ├── public/
│   │   ├── manifest.json         # Full PWA manifest (installable on iOS/Android/Desktop)
│   │   └── icons/
│   └── src/
│       ├── app/
│       │   ├── layout.tsx        # Theme provider, Beginner Mode context, Glass Shell
│       │   ├── page.tsx          # Command Center Dashboard (Market Pulse + Watchlist + Quick Search)
│       │   ├── stock/[ticker]/page.tsx # Deep Stock Analyser + ML Predictor + Plain-English Breakdown
│       │   ├── lab/page.tsx      # Strategy Backtesting & Model Comparison Lab
│       │   ├── portfolio/page.tsx # Virtual Paper-Trading Simulator
│       │   ├── academy/page.tsx  # Zero-to-Pro Interactive Learning Hub & Glossary
│       │   ├── screener/page.tsx # Futuristic Stock Screener (NSE & US presets)
│       │   └── auth/page.tsx     # Sign In / Sign Up / Continue as Guest
│       ├── components/
│       │   ├── glass/            # Liquid Glass primitives (GlassCard, GlassNav, GlassPill, AmbientOrb)
│       │   ├── charts/           # TradingView Lightweight Candlestick + Forecast Cone + Indicator Subplots
│       │   ├── beginner/         # BeginnerTooltip, ExplainOverlay, GuidedTour, GlossaryDrawer
│       │   ├── analysis/         # SignalGauge, RiskRadar, SentimentMeter, FundamentalGrid
│       │   ├── ml/               # ForecastCard, ModelLeaderboard, FeatureImportanceBar, AccuracyTracker
│       │   └── portfolio/        # TradeTicketModal, HoldingsTable, EquityCurve
│       ├── hooks/                # React Query / SWR hooks, BeginnerMode hook, DebouncedSearch
│       ├── lib/                  # Typed API client, currency/number formatters, constants
│       └── types/                # Shared TypeScript interfaces mirroring Pydantic schemas
├── render.yaml                   # Infrastructure-as-Code Render Blueprint
├── vercel.json                   # Vercel routing & headers
├── docker-compose.yml            # Optional one-command local preview (Postgres + Redis + API + Web)
├── .env.example
└── README.md                     # Zero-knowledge setup & 1-click cloud deploy guide
```

---

## 3. COMPLETE FEATURE SPECIFICATION (A TO Z)

### A. Market Data & Universal Search Engine
- **Smart Ticker Search & Autocomplete:** Instant search supporting company names and symbols across NSE (`.NS`), BSE (`.BO`), NASDAQ/NYSE, major indices (`^NSEI`, `^GSPC`, `^IXIC`), and crypto (`BTC-USD`). Includes curated quick-chips for beginners (e.g., *India Blue Chips: TCS.NS, RELIANCE.NS, HDFCBANK.NS, INFY.NS* and *US Tech: AAPL, NVDA, MSFT, GOOGL*).
- **Multi-Timeframe OHLCV Engine:** Supports `1M`, `3M`, `6M`, `1Y`, `2Y`, `5Y`, and `MAX` ranges with automatic split/dividend adjustment, missing-day forward handling, and timezone normalization.
- **Resilient Caching & Graceful Degradation:** Upstash Redis caches quotes (60s during market hours, 15m after hours) and historical dataframes (30m). If an upstream feed rate-limits or fails, serve stale-while-revalidate cache with a clear `"Delayed / Cached Data"` badge rather than crashing.

### B. Deep Technical & Fundamental Analyser
1. **Trend Indicators:** SMA (20, 50, 200), EMA (9, 21, 50), Golden Cross / Death Cross detector, MACD (12, 26, 9) with histogram divergence, ADX (trend strength), Ichimoku Cloud baseline.
2. **Momentum & Oscillators:** RSI (14) with overbought (70+) / oversold (30-) zones, Stochastic Oscillator (%K, %D), Williams %R, Rate of Change (ROC).
3. **Volatility & Volume:** Bollinger Bands (20, 2σ) with Squeeze detection, ATR (Average True Range), OBV (On-Balance Volume), VWAP, Relative Volume spike detector.
4. **Automatic Chart Structure:** Algorithmic detection of recent **Support & Resistance** price zones and common **Candlestick Patterns** (Doji, Hammer, Bullish/Bearish Engulfing, Morning/Evening Star) plotted directly as chart markers.
5. **Fundamental Health Snapshot:** Market Cap, P/E Ratio, Forward P/E, PEG Ratio, Price-to-Book, ROE, Profit Margin, Debt-to-Equity, Dividend Yield, 52-Week High/Low Position Bar, and Sector comparison.
6. **Risk Analytics Module:** Annualized Volatility, Sharpe Ratio, Sortino Ratio, Max Drawdown (with peak-to-trough dates), Beta vs Benchmark (`^NSEI` for Indian stocks, `^GSPC` for US stocks), and Historical Value-at-Risk (95% daily VaR).
7. **News & Sentiment Pulse:** Fetch latest ticker-specific news headlines via Yahoo/RSS feeds, score each headline (Bullish / Neutral / Bearish) using an offline fast financial lexicon + VADER sentiment analyzer (zero paid LLM key required), and display an aggregate **Sentiment Gauge** with clickable headline cards.
8. **Transparent Composite Score (0–100):** Weighted breakdown across Trend (30%), Momentum (20%), Volatility/Risk (15%), Fundamentals (20%), and News Sentiment (15%) — showing the exact formula and sub-scores so nothing is a black box.

### C. Futuristic Multi-Model ML Predictor Engine
1. **Strict Leak-Free Feature Engineering (`features.py`):**
   - Lagged log-returns (`t-1` through `t-10`), rolling mean/std of returns (5d, 10d, 20d), RSI, MACD diff, Bollinger Band position (`%B`), ATR ratio, Volume z-score, distance from SMA20/SMA50, and cyclical calendar encodings (day-of-week, month sin/cos).
   - Target engineering: Predict **next-step log-returns** (stationary) and reconstruct prices rather than naively regressing raw non-stationary prices.
2. **Multi-Model Tournament & Ensemble (`models.py` + `ensemble.py`):**
   - **Baseline Benchmark:** Naive Persistence (Random Walk: tomorrow = today) — *every ML model is explicitly compared against this baseline so users see honestly whether ML beats a coin flip!*
   - **Model 1:** `Ridge` / `ElasticNet` Linear Regressor (fast, interpretable trend baseline).
   - **Model 2:** `RandomForestRegressor` (captures non-linear indicator interactions).
   - **Model 3:** `HistGradientBoostingRegressor` (fast, light-memory gradient boosted trees ideal for cloud free-tier RAM limits).
   - **Ensemble Combiner:** Inverse-RMSE weighted blend of the top-performing models on the chronological validation split.
3. **Horizons & Uncertainty Cones:**
   - Generate **1-Day**, **7-Day**, and **30-Day** forward trajectories using iterative multi-step or direct horizon models.
   - Compute **80% and 95% Prediction Intervals (Conformal / Residual-Scaled Volatility Cones)** rendered as translucent glowing bands on the chart so users immediately visualize forecast uncertainty widening over time.
4. **Explainable AI ("Why Did the AI Predict This?") (`explain.py`):**
   - Compute top 5 positive and negative feature drivers for the current forecast.
   - Translate technical feature names into plain English (e.g., *"20-day trend is upward (+2.4% above 50-day average)"* or *"RSI is 74 (overbought), pulling short-term forecast slightly downward"*).
5. **Live Forecast Accountability Ledger:**
   - Save forecasts into Neon PostgreSQL (`forecast_logs`).
   - A nightly **GitHub Actions** workflow fetches actual closing prices for matured predictions and computes real-world live accuracy, displayed in the app's **Model Accountability Dashboard**.

### D. Walk-Forward Strategy & Model Backtesting Lab (`/lab`)
- Let users test classic beginner strategies AND ML-signal strategies over historical periods (`1Y`, `2Y`, `5Y`) with configurable initial capital (e.g., `₹1,00,000` or `$10,000`) and realistic transaction fee / slippage settings:
  - **SMA Crossover Strategy** (Fast SMA vs Slow SMA)
  - **RSI Mean-Reversion Strategy** (Buy oversold < 30, Sell overbought > 70)
  - **ML Ensemble Signal Strategy** (Long when predicted return exceeds threshold)
  - **Buy & Hold Benchmark** (always plotted side-by-side)
- Output: Interactive Equity Curve, Drawdown Chart, Total Return %, CAGR %, Win Rate %, Profit Factor, Max Drawdown %, Sharpe Ratio, and Trade-by-Trade Log exportable to CSV.

### E. Interactive Zero-Knowledge Academy & Guided Co-Pilot (`/academy` + Global Toggle)
- **Global "Beginner Mode" Toggle (ON by default for new users):**
  - Displays a subtle `?` info pill next to every metric, indicator, and ML term. Tapping opens a Liquid Glass popover with: **What it is (1 sentence)**, **Real-world analogy**, **What this stock's current number means**, and **Common beginner mistake**.
  - Renders an auto-generated **"Plain-English Summary Card"** at the top of every stock page (e.g., *"Right now, TCS.NS is in a gentle uptrend with moderate volatility. Momentum is healthy (not overheated), and the AI ensemble leans slightly bullish over the next 7 days, though real-world earnings or news can shift this."*).
- **Interactive Guided Onboarding Tour:** First-time visitors get a 5-step skippable interactive spotlight walkthrough explaining how to search a stock, read a candlestick, toggle indicators, read the AI prediction cone, and place a virtual practice trade.
- **6-Module Built-In Curriculum (Stored Progress in DB/LocalStorage):**
  1. *Module 1: What Is a Stock & How to Read Candlesticks*
  2. *Module 2: Trends & Moving Averages (SMA/EMA)*
  3. *Module 3: Momentum & Timing (RSI, MACD & Volume)*
  4. *Module 4: Risk, Volatility & Why Drawdowns Matter*
  5. *Module 5: How Machine Learning Predicts (and Fails at) Stocks*
  6. *Module 6: Building & Testing Your First Strategy Without Risking Money*
  - Each module includes bite-sized visual lessons, a live mini-interactive widget or real stock link, and a 3-question check-your-understanding quiz with XP badges.
- **Searchable 60-Term Visual Glossary Drawer:** Accessible from anywhere via shortcut `Cmd/Ctrl + K` or the top nav.

### F. Virtual Paper-Trading Simulator (`/portfolio`)
- Zero real money required. New users start with virtual cash (`$10,000` USD and/or `₹10,00,000` INR).
- Execute virtual **Market Buy / Sell** orders at current fetched prices, track live unrealized & realized P&L, portfolio allocation donut chart, benchmark comparison, and trade journal notes (so beginners learn discipline and record *why* they made a trade).
- **Cloud Watchlists & Price/Signal Alerts:** Save favorite stocks, organize into custom lists, and set condition alerts (e.g., *Price crosses above ₹4,000*, *RSI drops below 30*, or *ML Signal turns Bullish*) checked by the scheduled cloud job and surfaced in an in-app Notification Center.

---

## 4. DATABASE SCHEMA (NEON POSTGRESQL + ALEMBIC)

Design normalized async SQLAlchemy 2.0 models with proper indexes and Alembic migrations:

1. `users`: `id (UUID)`, `email (unique)`, `password_hash`, `display_name`, `preferred_market (IN|US)`, `beginner_mode (bool, default True)`, `created_at`, `updated_at`.
2. `watchlists` & `watchlist_items`: `id`, `user_id`, `name`, `ticker`, `added_at`, `notes`.
3. `paper_accounts`: `id`, `user_id`, `currency (INR|USD)`, `cash_balance (Numeric)`, `initial_capital (Numeric)`, `created_at`.
4. `paper_positions`: `id`, `account_id`, `ticker`, `quantity (Numeric)`, `avg_entry_price (Numeric)`, `updated_at`.
5. `paper_trades`: `id`, `account_id`, `ticker`, `side (BUY|SELL)`, `quantity`, `execution_price`, `fee`, `thesis_note`, `executed_at`.
6. `forecast_logs`: `id`, `ticker`, `horizon_days`, `model_version`, `predicted_price`, `lower_80`, `upper_80`, `lower_95`, `upper_95`, `baseline_price`, `actual_price (nullable)`, `abs_error (nullable)`, `direction_correct (nullable)`, `created_at`, `target_date`, `evaluated_at`.
7. `backtest_runs`: `id`, `user_id (nullable)`, `ticker`, `strategy_name`, `params_json`, `metrics_json`, `created_at`.
8. `alert_rules` & `notifications`: `id`, `user_id`, `ticker`, `condition_type (PRICE_ABOVE|PRICE_BELOW|RSI_LOW|RSI_HIGH|ML_BULLISH)`, `threshold`, `is_active`, `last_triggered_at`.
9. `academy_progress`: `id`, `user_id`, `module_id`, `completed (bool)`, `quiz_score`, `completed_at`.

*Note: Support full **Guest Mode** (using browser `localStorage` for watchlists, paper trades, and Academy progress) so anyone visiting the live cloud URL can use 100% of the app immediately without even creating an account, with a 1-click "Save Progress to Cloud Account" upgrade.*

---

## 5. API CONTRACT (`/api/v1`)

All endpoints return consistent JSON envelopes (`{ "data": ..., "meta": { "cached": bool, "timestamp": ISO8601, "disclaimer": "..." } }`) with proper HTTP status codes and OpenAPI docs at `/docs`.

| Method | Endpoint | Purpose |
| :--- | :--- | :--- |
| `GET` | `/health` | Liveness + DB & Redis connectivity status |
| `POST` | `/api/v1/auth/register`, `/login`, `/refresh` | JWT authentication (Argon2/bcrypt) |
| `GET` | `/api/v1/market/search?q=TCS` | Fuzzy ticker & company search (NSE + US) |
| `GET` | `/api/v1/market/pulse` | Live overview cards for NIFTY 50, SENSEX, S&P 500, NASDAQ, BTC + trending movers |
| `GET` | `/api/v1/market/history/{ticker}?range=1Y&interval=1d` | Cleaned OHLCV series + metadata (currency, exchange, market status) |
| `GET` | `/api/v1/analysis/{ticker}?range=1Y` | Full technical indicators, chart patterns, support/resistance, fundamentals, risk metrics, news sentiment, composite score, and Beginner Plain-English summary |
| `POST` | `/api/v1/predict/{ticker}` | Runs leak-free multi-model ensemble for `{ horizon_days: 1|7|30 }`; returns forecast path, 80%/95% cones, model leaderboard (vs Naive baseline), feature importance explanations, and logs forecast |
| `GET` | `/api/v1/predict/accuracy` | Historical real-world accuracy stats from `forecast_logs` |
| `POST` | `/api/v1/backtest/run` | Executes walk-forward strategy backtest; returns equity curve, drawdown, metrics, and trade list |
| `GET/POST/DELETE` | `/api/v1/watchlists` | Cloud watchlist CRUD |
| `GET/POST` | `/api/v1/paper-trade/account`, `/orders`, `/reset` | Virtual paper-trading execution & live P&L |
| `GET/POST/DELETE` | `/api/v1/alerts` | Condition-based alert rules & triggered notifications |
| `GET/POST` | `/api/v1/academy/modules`, `/glossary`, `/progress` | Learning curriculum, searchable glossary, and quiz completion |

---

## 6. FUTURISTIC LIQUID GLASS UI/UX DESIGN SYSTEM

### Visual Language
- **Apple Liquid Glass Aesthetic:**
  - Deep obsidian canvas (`#06080F`) in Dark Mode with subtle slow-drifting ambient aurora mesh gradients (electric cyan `#38BDF8`, aurora indigo `#6366F1`, emerald pulse `#10B981`); clean frosted alabaster (`#F4F7FB`) in Light Mode.
  - Translucent glass panels (`backdrop-filter: blur(24px) saturate(180%)`), delicate `1px` specular inner top-edge highlights (`rgba(255,255,255,0.14)`), smooth `20px–28px` corner radii, and soft elevation shadows.
  - Typography: Inter / Plus Jakarta Sans for headings & prose, JetBrains Mono with `font-variant-numeric: tabular-nums` for all prices, percentages, and tables so digits never jitter.
  - Semantic market colors: Emerald (`#10B981`) for bullish/positive, Coral Rose (`#F43F5E`) for bearish/negative, Amber (`#F59E0B`) for neutral/caution, Cyan (`#38BDF8`) for AI Forecast projections.
- **Interactive Financial Charts (`lightweight-charts` by TradingView + Recharts):**
  - Smooth pinch-to-zoom & pan candlestick/area charts with toggleable overlays (SMA 20/50/200, EMA 21, Bollinger Bands, Support/Resistance lines, AI Forecast Cone).
  - Synced subplot toggle for RSI, MACD, and Volume.
- **Mobile-First On-The-Go PWA:**
  - Floating bottom glass dock on mobile (`Home`, `Search`, `Predict`, `Portfolio`, `Learn`), sleek translucent sidebar/top command bar on desktop.
  - `Cmd/Ctrl + K` global Command Palette to jump to any stock, run a prediction, or look up any glossary term in 2 keystrokes.
  - Responsive skeletons (shimmering glass cards) during cloud cold-starts or ML training, with a friendly progress indicator (*"Waking cloud engine..."* / *"Training 3 ML models on 2 years of data..."*).

---

## 7. SECURITY, PERFORMANCE & CLOUD RELIABILITY

- **Memory & Cold-Start Optimization (Critical for Free Cloud Tier):**
  - Render Free instances have 512 MB RAM. Keep the Python Docker image lean: use `scikit-learn`, `numpy`, `pandas`, `scipy`, and `vaderSentiment` — **do NOT install heavy 2GB+ packages like PyTorch or TensorFlow** that will OOM-crash a 512 MB cloud container.
  - Use `HistGradientBoostingRegressor`, `RandomForestRegressor(n_estimators=80, max_depth=8)`, and `Ridge` — fast (< 1.5s training time), low memory (< 80 MB peak), and strong on tabular financial features.
  - Cache trained model outputs per `(ticker, horizon, trading_day)` in Redis for 4 hours so repeat views load in < 50ms.
- **Security Hardening:**
  - Strict CORS allowlist (`FRONTEND_URL`), security headers (CSP, HSTS, X-Frame-Options), input regex validation on ticker symbols (`^[A-Za-z0-9.^=-]{1,15}$`), parameterized SQL queries only, and per-IP rate limiting on `/predict` and `/backtest` endpoints.
- **Mandatory Educational Disclaimer:**
  - Persistent subtle footer banner and forecast card note: *"For educational and research purposes only. Market predictions carry inherent uncertainty and are not financial or investment advice."*

---

## 8. CLOUD DEPLOYMENT BLUEPRINTS & AUTOMATION

Generate ready-to-deploy cloud config files so the user can go live in under 10 minutes with zero manual server administration:

1. **`render.yaml`:** Defines the Dockerized FastAPI web service, health check path (`/health`), auto-deploy from `main`, and required env var placeholders (`DATABASE_URL`, `REDIS_URL`, `JWT_SECRET`, `FRONTEND_URL`).
2. **`vercel.json` & `frontend/next.config.ts`:** Configures `NEXT_PUBLIC_API_URL`, PWA manifest caching, and security headers.
3. **`.github/workflows/ci.yml`:** Runs on every push/PR — Backend (`ruff`, `pytest` including leakage tests) + Frontend (`eslint`, `tsc --noEmit`, `next build`).
4. **`.github/workflows/ml-nightly-eval.yml`:** Runs daily at 18:30 UTC (after both Indian NSE and US markets close) — hits a protected cron endpoint or runs a lightweight Python script against `DATABASE_URL` to grade matured `forecast_logs` against real closing prices and evaluate active user alerts.
5. **`README.md`:** A crystal-clear, 0-knowledge step-by-step cloud deployment guide showing exact clicks to connect GitHub -> Neon (Free Postgres) -> Upstash (Free Redis) -> Render (Free Backend) -> Vercel (Free Frontend), plus how to install the PWA on Android/iOS home screens.

---

## 9. PHASED EXECUTION PLAN FOR CODEX

Execute strictly in order. Complete every phase's **Acceptance Gate** before moving to the next phase, and log progress in `.agent/PROGRESS.md`.

### Phase 0: Repository Foundation & Agent Memory
- Initialize monorepo folders, `.gitignore`, `.env.example`, `docker-compose.yml`, `README.md`, and `.agent/` docs.
- **Gate:** Repo structure matches Section 2; `git status` clean.

### Phase 1: Backend Core, Database & Auth
- Build FastAPI app factory, Pydantic Settings, Neon-compatible async SQLAlchemy 2.0, Alembic initial migration for all 9 tables, Upstash Redis cache with in-memory fallback, JWT auth, and `/health`.
- **Gate:** `alembic upgrade head` succeeds; `/health` returns `200 OK`; auth register/login tests pass.

### Phase 2: Market Data, Technicals, Fundamentals & Sentiment
- Implement resilient `yfinance` adapter (NSE + US + Indices), 25+ technical indicators, candlestick & support/resistance detector, fundamental parser, risk metrics, news sentiment analyzer, and 0–100 Composite Scorer.
- **Gate:** Pytest suite validates all indicators against deterministic fixtures with zero NaN crashes on short histories.

### Phase 3: Leak-Free ML Ensemble & Explainability Engine
- Implement `features.py`, `models.py` (Naive Baseline + Ridge + RandomForest + HistGradientBoosting), `ensemble.py` (inverse-RMSE weighting + 80%/95% uncertainty cones), `explain.py` (plain-English feature drivers), and `forecast_logs` persistence.
- **Gate:** `test_ml_leakage.py` proves future rows are never seen during fit/transform; `/api/v1/predict/AAPL` and `/api/v1/predict/TCS.NS` complete in < 3s and stay under 150 MB RAM.

### Phase 4: Walk-Forward Backtester & Paper-Trading Engine
- Implement `backtest.py` (SMA Crossover, RSI Reversion, ML Signal, Buy & Hold) and `paper_trade.py` (INR & USD virtual accounts, buy/sell execution, P&L, thesis journal, reset).
- **Gate:** Backtest unit tests verify realistic cash/position accounting and fee deduction; paper-trading endpoints pass integration tests.

### Phase 5: Zero-Knowledge Academy & Plain-English Explainer Engine
- Author all 6 interactive learning modules with quizzes, 60-term glossary with analogies, and dynamic contextual stock explainer generator.
- **Gate:** `/api/v1/academy/*` endpoints return full curriculum, glossary search works, and every indicator has a beginner explanation.

### Phase 6: Futuristic Liquid Glass Frontend Core & Navigation
- Scaffold Next.js 15 + Tailwind v4 + Framer Motion + PWA manifest + Liquid Glass component library + Dark/Light theme toggle + Global Beginner Mode toggle + `Cmd/Ctrl + K` Command Palette + Mobile Floating Glass Dock.
- **Gate:** `npm run build` & `tsc --noEmit` succeed with zero errors; responsive at 375px mobile and 1440px desktop.

### Phase 7: Command Center, Deep Stock Analyser & ML Prediction Views
- Build `/` (Market Pulse for India & US, Watchlist, Quick Search, Guided Tour), `/stock/[ticker]` (TradingView Lightweight Candlestick + Indicators + Glowing AI Forecast Cone + Plain-English Summary Card + Feature Drivers + Risk & Sentiment Panels + Fundamentals), and `/screener`.
- **Gate:** Searching `TCS.NS` or `AAPL` renders full interactive chart, forecast cone, beginner tooltips, and graceful loading states.

### Phase 8: Backtesting Lab, Paper-Trading Portfolio & Academy UI
- Build `/lab` (interactive strategy configurator + equity curve + trade table CSV export), `/portfolio` (virtual trade ticket, holdings, P&L curve, journal), `/academy` (interactive lessons, quizzes, XP progress, glossary drawer), and `/auth`.
- **Gate:** Full end-to-end Guest Mode flow works without backend login; authenticated cloud sync persists across reloads.

### Phase 9: Cloud DevOps, CI/CD & Production Hardening
- Finalize `backend/Dockerfile`, `backend/start.sh`, `render.yaml`, `vercel.json`, `.github/workflows/ci.yml`, `.github/workflows/ml-nightly-eval.yml`, rate limiting, CORS verification, and comprehensive `README.md` cloud deploy guide.
- **Gate:** Docker image builds cleanly; all backend `pytest` and frontend `next build` checks pass in CI simulation; memory stays well within 512 MB limit.

### Phase 10: Final Audit & Zero-Knowledge Handoff
- Run full QA pass across mobile and desktop viewports, verify zero hardcoded secrets, verify all educational disclaimers are visible, and write a clear final summary in `.agent/PROGRESS.md` listing the exact 5 steps the user needs to click on GitHub, Neon, Upstash, Render, and Vercel to launch live.

---

## 10. FINAL INSTRUCTION TO CODEX

Begin immediately at **Phase 0**. Think carefully like a staff engineer, write clean modular code, never cut corners with fake data, optimize for free-tier cloud reliability, and make the app so intuitive that a complete beginner can open it on their phone on day one and genuinely understand the stock market and machine learning.
