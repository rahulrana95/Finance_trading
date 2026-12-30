# TODO: Milestones and Tasks

**Rules for this list**
- Every task is **≤ 6 hours**. Bigger tasks get split.
- Every code task ships with its tests (`TESTING.md`): 100% line + branch coverage,
  positive, negative and edge cases. A task is not `done` until CI is green.
- Commit messages and branches start with the task ID, e.g. `T2.3: Black-76 Greeks`.
- Owner: **Claude** (builds) or **You** (decides / sets up accounts / reviews).
- Status: `todo` · `doing` · `review` · `done` · `blocked`

## ▶ Now working on

| Task | Milestone | Branch / change | Owner |
|---|---|---|---|
| T4.33 Momentum Rider in Koshava; T4.32 Momentum Rider; T4.31 Momentum rotation; T4.30 One-stock search; T4.29 Pattern study; T4.28 Live signals engine (v2: 3 horizons, Dhan feed, paper trades); T4.27 Large caps: rule combos on the reliable 20; T4.26 Intraday option-selling search (1-min data, walk-forward); T4.25 Backtest results to JSON for the Algos app; T4.24 Nifty 100 stocks: stability + long-only strategies (point-in-time); T4.23 Trend Rider minimum-credit rule (skip under 10 points); T4.22 Index search: 252 signal combos on Nifty, Bank Nifty, Fin Nifty, Midcap, Sensex; T4.21 Trend Rider pre-close alert (email + WhatsApp, DigitalOcean); T4.20 Swing Pilot + Up Pilot; T4.19 Crosses traded both ways (puts + calls); T4.18 Names + folder suffixes: Cross Pilot, Green Flip, Trend Rider; T4.17 Trend Put Spread on Bank Nifty + stocks; T4.16 Trend Put Spread audit; T4.15 Trend Put Spread = tested combo + reproducing backtest; T4.14 Combo search 2019–2026; T4.13 MACD flips on real option prices + option data cache; T4.12 Trend Put Spread + 50-day rule and sizing; T4.11 Both strategies on real option prices; T4.10 MACD histogram flip study; T4.9 EMA 9/21 cross study; T4.8 Market-move research (calm score) | M4 | `claude/wizardly-shannon-w509vv` | Claude |
| K1.1 Koshava API (Google sign-in, 30-day sliding session, algo decisions + results); K1.2 Koshava web (Angular + PrimeNG); K1.3 end-to-end tests; K1.4 one image + Railway | K1 | `claude/wizardly-shannon-w509vv` | Claude |
| V2.30 live charts with indicators and recorded periods (review); V2.29 options paper agent (review); V2.28 v1 engine in the v2 image; V2.27 F&O tag with lot size; V2.26 company logos; V2.25 NSE index database and filter; V2.24 bounce check with support/resistance; V2.23 fall range filter; V2.22 priority sort and dropdown fix; V2.21 market cap, money traded, sortable columns, size filter, chart hover, "why it fell" (after V2.20 redesign); next V2.11 sign-in, then trades after decision D1 | v2 | `claude/wizardly-shannon-w509vv` | Claude |

---

## M0. Planning and foundations

| ID | Task | Est. | Owner | Status |
|---|---|---|---|---|
| T0.1 | Goal, rules, guardrails, architecture docs | — | Claude | done |
| T0.2 | Owner decisions round (14 questions) → `DECISIONS.md` | — | You + Claude | done |
| T0.3 | Repo skeleton per `ENGINEERING.md` §6: `backend/` (uv, ruff, mypy strict, pytest + 100% branch coverage), `make` targets. (UI scaffold moved to T8.1) | 4h | Claude | done |
| T0.4 | CI on GitHub Actions: lint, typecheck, tests, **coverage gate 100% line + branch**, fails on any skip | 4h | Claude | done |
| T0.5 | Test framework: pytest, xdist, hypothesis (deterministic CI profile), time-machine, `tests/support/` | 3h | Claude | done |
| T0.6 | Secrets handling: `.env.example`, git-ignore, secret scan in CI (gitleaks) | 2h | Claude | done |
| T0.8 | `import-linter` boundaries, pre-commit hooks, dependency audit, complexity limits | 3h | Claude | done |
| T0.9 | Core utils: `Clock`, money (`Decimal`), structlog setup with redaction filter, error hierarchy | 5h | Claude | done |
| T0.10 | `limits` module + test that it matches the `AGENTS.md` §1 table | 3h | Claude | done |
| T0.7 | Create Telegram bot (@BotFather); decide on domain | 1h | You | todo |

## M1. Historical data

| ID | Task | Est. | Owner | Status |
|---|---|---|---|---|
| T1.1 | Research sources (Dhan expired options, NSE bhavcopy, paid minute vendors): years, granularity, bid/ask, cost → `DATA_SOURCES.md` | 4h | Claude | review |
| T1.2 | Pick source | — | You | todo |
| T1.2b | Confirm the go / no-go bar for the backtest (`ARCHITECTURE.md` §12) | — | You | done |
| T1.3 | NSE bhavcopy downloader: both formats, resumable, SHA-256 manifest, limited retries | 5h | Claude | review |
| T1.4a | Bhavcopy parser: both formats → one normalized daily bar (Nifty options + futures), strict schema check | 5h | Claude | review |
| T1.4b | Data validator: gaps, bad prices (high < low, negative), duplicates, expiry checks, report | 5h | Claude | review |
| T1.5 | Store as Parquet (one file per day, source checksum) + loader API + build CLI | 4h | Claude | review |

## M2. Core domain (pure logic, no network)

| ID | Task | Est. | Owner | Status |
|---|---|---|---|---|
| T2.1a | Instruments model: option contract, leg, credit spread, iron condor, with structure validation | 4h | Claude | review |
| T2.1b | Lot size + expiry history derived from data (OI gcd per expiry), checked vs UDiFF lot sizes | 4h | Claude | review |
| T2.1c | Lot size timeline from the full 2019→today data: neighbour-expiry consensus, revision dates, resolve UNKNOWN / long-dated monthlies; owner spot-check | 4h | Claude | review |
| T2.1d | Holiday-moved expiries re-labelled on live contracts (2023-06-29 -> 06-28): one contract, one expiry | 1h | Claude | review |
| T2.2 | Market calendar: NSE holidays, Tuesday expiry, shifted expiries, "next week's expiry" rule | 4h | Claude | review |
| T2.3 | Greeks wrapper on `vollib` (Black-76; py_vollib is deprecated): forward from put-call parity, IV, delta/gamma/theta/vega | 5h | Claude | review |
| T2.4 | Greeks cross-check vs QuantLib + golden values + edge cases (deep OTM, near expiry, no IV solution) | 4h | Claude | review |
| T2.5 | Cost model: date-aware statutory charges (STT, exchange, SEBI, stamp, IPFT, GST) + Groww brokerage. Slippage lives in the fill simulator (T4.2) | 4h | Claude | review |
| T2.6 | Position P&L and max-loss calculator per position and portfolio | 4h | Claude | review |

## M3. Rules and risk engine (guardrails in code)

| ID | Task | Est. | Owner | Status |
|---|---|---|---|---|
| T3.1 | Rule checks for every `AGENTS.md` §1 limit (delta, structure, expiry, counts, margin) | 6h | Claude | review |
| T3.2 | Risk budget tracker: weekly / monthly / yearly loss, remaining budget, max-loss vs budget | 5h | Claude | review |
| T3.3 | Entry filters: min credit, events, time window, VIX bands (parameters from config) | 4h | Claude | review |
| T3.3b | Liquidity filter: min OI / volume, max bid-ask spread % per leg (`RULES.md` §3). Backtest part (min contracts traded per leg, sane spread prices) done in T4.3b; live bid-ask part still todo | 3h | Claude | todo |
| T3.4 | Exit rules: profit target, 2× stop, strike touch, time exit, budget breach; safe leg order for entry / exit (`AGENTS.md` §2) | 5h | Claude | review |
| T3.4b | Adjustment rules: close tested side / roll untested side, ≤ 1 per position, never increases max loss (`RULES.md` §5) | 4h | Claude | todo |
| T3.5 | Kill switch + fail-closed checks (stale data, ledger mismatch) | 3h | Claude | review |
| T3.6 | Mutation testing (mutmut) on `core/rules` + risk modules in CI; no surviving mutants (`TESTING.md` §3) | 4h | Claude | review |

## M4. Backtester (rules only, L0)

| ID | Task | Est. | Owner | Status |
|---|---|---|---|---|
| T4.0 | Spike: evaluate NautilusTrader for backtest + live parity with Indian options data → decided: own replay engine for daily backtest (`DECISIONS.md`) | 2h | Claude | done |
| T4.1 | Replay engine (own, per T4.0): steps through history, no look-ahead (guard tests) | 6h | Claude | review |
| T4.2 | Fill simulator: bid/ask + slippage + costs | 4h | Claude | review |
| T4.2b | Mark price: settle, or close when NSE reports settle 0 (found by the full-history run) | 1h | Claude | review |
| T4.3 | Candidate generator: 9 candidates/day (3 structures × 3 deltas) × widths | 5h | Claude | review |
| T4.3b | Candidates only from liquid legs (min contracts traded) with sane prices (0 < credit < width) | 2h | Claude | review |
| T4.4 | Counterfactual results for every candidate | 4h | Claude | review |
| T4.5 | Metrics report: return, max DD, worst week/month, trades, win rate, avg win/loss | 4h | Claude | review |
| T4.5b | P&L attribution: theta, delta, gamma, vega, costs per trade | 4h | Claude | review |
| T4.6 | Walk-forward parameter search (width, min credit, target, delta; MACD on/off and VIX bands once those inputs exist) | 6h | Claude | review |
| T4.6b | Replay the walk-forward choices through the engine with account limits (needs a margin estimate per position) | 4h | Claude | todo |
| T4.6c | First walk-forward run recorded in `BACKTEST_RESULTS.md` (no edge out of sample on daily data) | 1h | Claude | review |
| T4.6d | Walk-forward run as a tested service (reproducible command, results file) instead of a scratch script | 3h | Claude | todo |
| T4.7a | Stress grid: re-price book for spot / IV / time shocks + collateral stress | 5h | Claude | todo |
| T4.7b | Volatility surface fit (SVI) for strike selection on thin quotes. IV only from OTM side and prices ≥ 1 tick (₹0.05), per T2.3/T2.4 findings | 6h | Claude | todo |
| T4.7c | Conservative bid/ask model when historical quotes are missing | 4h | Claude | todo |
| T4.7d | Overfitting statistics: deflated Sharpe, CSCV, bootstrap intervals | 5h | Claude | todo |
| T4.7e | Cross-check a few results against AlgoTest / Opstra | 3h | Claude | todo |
| T4.7f | Run tracking (MLflow or run table): data hash, params, results | 4h | Claude | todo |
| T4.8 | Research: what predicts Nifty's weekly move (calm score), train / validation / holdout, logged in `BACKTEST_RESULTS.md`; scripts in `research/2026-11-market-moves/` | 6h | Claude | review |
| T4.9 | Research: Nifty daily EMA 9/21 crosses (2024 to 2026): move against entry till next expiry and till the cross back; price-only touch check at 2.5% (versions A, A6, B); 2026 hedged option-selling replay on NSE prices; now the Nifty 50 9-21 EMA Cross Spread strategy with a runnable signal in `strategies/nifty50_9_21_ema_cross_spread_cross_pilot/` | 5h | Claude | review |
| T4.10 | Research: Nifty daily MACD (12,26,9) histogram flips in 2026, red→green and green→red, morning entry at the flip price and confirmed close entry, held to the next weekly expiry; finish side, worst move against, best move in favour; close entry for each year 2016 to 2026 with safe-at-X% check; now the Nifty 50 MACD Flip Spread strategy with a runnable signal in `strategies/nifty50_macd_flip_spread_green_flip/` | 5h | Claude | review |
| T4.11 | Research: replay the EMA Cross Spread and MACD Flip Spread on 2026 NSE option prices (distances 1–3%, nearest vs 6+ day expiry, hold vs stop/target exit), size for a 20% yearly target, and check what the losing put trades had in common (50-day average filter) (`strategies/portfolio_2026/`) | 3h | Claude | review |
| T4.12 | Add the 50-day average rule and lot sizing (`--risk`, `--credit`) to both signal scripts; EMA down crosses no entry by default; new Nifty 50 Trend Put Spread (both signals, put side only, 1% below, one trade per expiry) in `strategies/nifty50_trend_put_spread_trend_rider/` | 4h | Claude | review |
| T4.13 | Research: MACD green flips on real NSE option prices, year by year from 2026 back (`option_year.py`); small committed Nifty option cache in `data/nse_options/` (strikes within 15%, expiries up to 45 days, about 6.5 MB a year) so each year is downloaded once | 3h | Claude | review |
| T4.14 | Research: search 5,184 option-selling combos (signals, filters, strike, width, expiry, exits, 3-week crash hedge) on real NSE option prices 2019–2026 at 7,500 units on ₹50 L, with in-sample ranking and walk-forward (`strategies/combo_search/`); option caches for 2019–2024 | 6h | Claude | review |
| T4.15 | Research: make the Trend Put Spread the best tested combo (EMA up cross or MACD green flip, 20-day trend, 1% put, 200 wide, nearest expiry, hold, one at a time, `--units`); `backtest.py` runs its own `decide()` on 2019–2026 real option prices and matches the combo search every year | 3h | Claude | review |
| T4.16 | Research: audit the Trend Put Spread backtest (look-ahead, strikes, slippage, liquidity, price checks, statistical luck) in `audit.py` | 2h | Claude | review |
| T4.17 | Research: same Trend Put Spread rules on Bank Nifty and 8 large-cap stocks on real NSE option prices (`strategies/multi_underlying/`) | 4h | Claude | review |
| T4.18 | Docs: name the three strategies Cross Pilot (EMA 9/21 cross), Green Flip (MACD flip) and Trend Rider (Trend Put Spread) in scripts, READMEs, the index and folder names (`_cross_pilot`, `_green_flip`, `_trend_rider`) | 0.5h | Claude | review |
| T4.19 | Research: trade EMA / MACD crosses both ways (up → put spread, down → call spread) on the priced 2019–2026 trades, with and without the 20-day trend filter (`strategies/combo_search/both_ways.py`) | 1h | Claude | review |
| T4.20 | Research: Swing Pilot (EMA both ways) and Up Pilot (EMA puts only) as runnable signals with backtests that run their own `decide()` and match `both_ways.md` | 2h | Claude | review |
| T4.21 | Alerts: Trend Rider pre-close alert 15:00–15:30 IST every 5 min, email (Resend/SendGrid) + WhatsApp (Twilio), Dockerfile and DigitalOcean steps (`deploy/trend_rider_alert/`); suggestion only, no orders | 3h | Claude | review |
| T4.22 | Research: index search, 7 signals x 3 sides x 3 filters x 4 distances on Nifty, Bank Nifty, Fin Nifty, Midcap Select (NSE) and Sensex (BSE), real option prices, walk-forward (`strategies/index_search/`); research only | 3h | Claude | review |
| T4.23 | Trend Rider rule 5: skip a trade whose credit is under 10 points (signal.py --credit, alert text, backtest default; --no-credit-rule reproduces the combo search) | 1h | Claude | review |
| T4.24 | Research: Nifty 100 stability ranking 2016–2026 and 9 long-only monthly strategies on a point-in-time universe (top 100 F&O stocks by turnover) 2019–2026, with survivorship check and walk-forward (`strategies/stocks_nifty100/`); research only | 3h | Claude | review |
| T4.25 | Backtests return their trade rows; `strategies/export_results.py` writes `results.json` (yearly table + every trade) for Trend Rider, Swing Pilot and Up Pilot, for the planned Algos app (v3); research only | 1h | Claude | review |
| T4.26 | Research: intraday Nifty option-selling search, 130,815 combos on 1-min option prices 2021–2026 (Hugging Face, CC-BY-NC), anchored yearly walk-forward with a rule fixed before running; `strategies/intraday_search/`. Outside AGENTS.md §1, research only | 6h | Claude | review |
| T4.27 | Research: large caps (Nifty 100 + 7 dropouts), reliable 20 re-chosen each January from the prior 5 years, 352 rule combos 2018–2026 with walk-forward; `strategies/large_cap_combos/`. Research only, long-only delivery | 3h | Claude | review |
| T4.28 | v2 live signals: `steady.signals` package (rules for short/medium/long, pre-trade check for AGENTS.md §10, paper book from append-only events, accuracy per horizon), Dhan LTP adapter, 5-minute scheduler job, `GET /api/signals`; 100% coverage. Paper only, no orders | 6h | Claude | review |
| T4.29 | Pattern study on the Nifty 500 (`strategies/pattern_study/`): 12 setups plus support break, train 2013-20 / test 2021-26 against a random baseline; per-stock pattern persistence; top stocks per sector with a walk-forward test; correlation within and across sectors. Research only | 4h | Claude | review |
| T4.30 | One-stock pattern search (`strategies/single_stock/`, ICICIBANK first): 759 pattern + filter + exit combinations, train 2015-21 / test 2022-26 vs buy-any-day base rate. Research only | 2h | Claude | review |
| T4.31 | Momentum rotation backtest (`strategies/momentum_rotation/`): top 10/20 by 6-1 month momentum among the 100/200 most traded stocks, ≤2 per industry, ≤6-month hold, optional Nifty 200-day filter, 2015-26 with costs. Research only | 3h | Claude | review |
| T4.32 | Momentum Rider (`strategies/stocks_momentum_rotation_momentum_rider/`): fixed-rule monthly signal for the momentum rotation (half capital, cash below Nifty's 200-day, ≤6-month hold), SELL/KEEP/BUY list, append-only log. Suggests only | 3h | Claude | review |
| T4.33 | Momentum Rider in Koshava: `AlgoKind` (options/stocks) in the contract, stock list and next check in each decision, stock card in the web app, pandas-free `rider.py` with background price download; API, web unit and e2e tests | 5h | Claude | review |
| T4.34 | Momentum Rider backtest of every entry and exit signal (`backtest.py`, `trades.csv`, `results.json`), shown in Koshava's Overview and Trades tabs | 3h | Claude | review |
| T4.35 | Nifty 50 breakout study: 17 conditions, train 2015–20 / test 2021–26, 24 definition checks (`strategies/nifty50_breakout_study`) | 3h | Claude | review |
| T4.36 | Nifty index breakout / support-break study 2008–2026: hold, follow-through and 20-day outcome, 10 conditions, train 2008–16 / test 2017–26 (`strategies/nifty_index_breaks`) | 2h | Claude | review |
| T4.37 | Hedged option selling after Nifty breaks: bull put / bear call spreads at delta 0.12/0.08/0.05, next week / 2 / 3 week expiry, real NSE prices 2019–26, exit day before expiry; fall table 2008–26; VIX estimate 2008–18 (`strategies/nifty_index_breaks/spreads.py`) | 4h | Claude | review |
| T4.38 | Research only (delta above the 🔒 limit): ATM put/call credit spreads, nearest and next-week expiry, 171 patterns, real NSE prices 2019–26, train/test (`strategies/nifty_atm_spreads`) | 2h | Claude | review |
| T4.39 | Research only (4-week expiry not allowed): monthly credit spreads, ATM and delta 0.12, after EMA 9/21, SMA 20/200 and MACD combos, one trade per expiry, real NSE prices 2019–26 (`strategies/nifty_atm_spreads/month.py`) | 2h | Claude | review |
| T4.40 | Trend Rider robustness: 36 nearby settings (distance, width, trend days) on real NSE prices; 'no losing year' depends on the exact 20-day trend check (`neighbours.py`) | 1h | Claude | review |
| T4.41 | Research only: Nifty 30-minute MACD histogram flips and zero crosses, 'stays within 20 points until the peak' vs random bars, 2026 and 2021–25 (`strategies/intraday_macd30`) | 1h | Claude | review |
| T4.42 | Research only: 30-minute Nifty rule search (36 conditions, pairs, both directions, 5 holds), picked on 2021–23, checked on 2024–26 and Oct–Dec 2026, vs same-time-of-day random (`strategies/intraday_macd30/search.py`) | 2h | Claude | review |
| T4.43 | Research only: 30-minute RSI(14) > 70 with real 1-minute option prices, slippage and charges (ATM/OTM bull put spreads, naked put for comparison, ATM call buy) vs every bar (`strategies/intraday_macd30/options_check.py`) | 1h | Claude | review |
| T4.44 | Research only: 30-minute MACD flips sold as hedged spreads (bull put on green, bear call on red), 27 enter/skip filters and pairs, train 2021–23 / test 2024–26, real option prices and costs (`strategies/intraday_macd30/macd_filters.py`) | 2h | Claude | review |
| T4.7 | Baseline results vs go / no-go bar (`ARCHITECTURE.md` §12); approve parameter set | 2h | You | todo |

## M5. Live data (Dhan) and storage

| ID | Task | Est. | Owner | Status |
|---|---|---|---|---|
| T5.1 | Verify Dhan TOTP login rules for data API; Groww read-only trade book API | 3h | Claude | todo |
| T5.2 | Dhan auth + session manager (TOTP if allowed, else manual-login flow + alert) | 5h | Claude | todo |
| T5.3 | Feed gateway: WebSocket, reconnect, stale detection, normalized ticks | 6h | Claude | todo |
| T5.4 | Option chain + Greeks snapshot (30 min), cross-check vs our Greeks | 4h | Claude | todo |
| T5.5 | Supabase schema: bars, snapshots, ledger, journal (append-only), RLS | 5h | Claude | todo |
| T5.6 | Ingest: Redis latest state, 1-min bars to Postgres, daily Parquet archive | 5h | Claude | todo |
| T5.6b | Margin estimate: broker margin API or SPAN-file estimate | 4h | Claude | todo |
| T5.7 | Railway deploy: services, Redis, health checks, logs | 4h | Claude | todo |

## M6. Daily decision and trade ticket (paper)

| ID | Task | Est. | Owner | Status |
|---|---|---|---|---|
| T6.1 | Feature builder shared by backtest and live (parity test: same input → same output) | 6h | Claude | todo |
| T6.2 | Entry engine at 10:00: candidates → rule filter → choose → size | 5h | Claude | todo |
| T6.3 | Trade ticket: legs, limit prices, broker SL levels → UI + Telegram | 4h | Claude | todo |
| T6.4 | Journal: decision with all candidates, reasons, features, model versions | 4h | Claude | todo |
| T6.5 | Paper fill simulator from live bid/ask | 4h | Claude | todo |

## M7. Position manager, monitoring, alerts

| ID | Task | Est. | Owner | Status |
|---|---|---|---|---|
| T7.1 | Ledger: positions per leg with position IDs | 4h | Claude | todo |
| T7.2 | Fill import from Groww (API or contract note) + manual entry, matched to suggestion | 6h | Claude | todo |
| T7.3 | 1-min checks: stops, targets, budget; 30-min snapshot | 5h | Claude | todo |
| T7.4 | Alerts: Telegram, levels, dedupe | 4h | Claude | todo |
| T7.5 | Alarm escalator: voice call (Twilio) repeat until acknowledged | 4h | Claude | todo |
| T7.6 | Heartbeat + daily summary at 15:30 | 3h | Claude | todo |

## M8. UI (Vercel + Supabase)

| ID | Task | Est. | Owner | Status |
|---|---|---|---|---|
| T8.1 | `ui/` scaffold (pnpm, TS strict, ESLint, Prettier, Vitest 100%) + Next.js app, Google login, allowlist, `/api` proxy to Railway with secret header | 5h | Claude | todo |
| T8.2 | Live page: positions table, P&L, risk gauges, kill switch (Realtime) | 6h | Claude | todo |
| T8.3 | Trades history page | 4h | Claude | todo |
| T8.4 | Performance page: week / month / year, equity + drawdown, vs baselines | 6h | Claude | todo |
| T8.5 | Decisions & review page (outcome + process labels) | 4h | Claude | todo |
| T8.6 | System health page | 3h | Claude | todo |
| T8.7 | Tax export (P&L, turnover, charges) | 4h | Claude | todo |

## M9. News engine

| ID | Task | Est. | Owner | Status |
|---|---|---|---|---|
| T9.1 | Event calendar (RBI, Budget, Fed, CPI, holidays) + loader | 4h | Claude | todo |
| T9.2 | Official sources: NSE / BSE / RBI / SEBI / PIB RSS collectors | 5h | Claude | todo |
| T9.3 | Trial 2 news APIs for 2 weeks; compare | 3h + 2 wk | Claude + You | todo |
| T9.4 | LLM classifier (type, severity, direction) + risk score + hard gate | 5h | Claude | todo |

## M10. ML layer (L1 + L2)

| ID | Task | Est. | Owner | Status |
|---|---|---|---|---|
| T10.1 | Labels: touch, profit-before-stop, realized vol, range | 4h | Claude | todo |
| T10.2 | HMM regime (filtered only) | 5h | Claude | todo |
| T10.3 | Volatility + range forecast vs HAR / GARCH baseline | 6h | Claude | todo |
| T10.4 | Touch-probability model (LightGBM, calibrated) | 6h | Claude | todo |
| T10.5 | Meta-model take / skip / size | 6h | Claude | todo |
| T10.6 | Purged walk-forward evaluation + acceptance report | 5h | Claude | todo |
| T10.7 | Model registry + shadow mode + drift fallback | 5h | Claude | todo |

## M10b. Operations

| ID | Task | Est. | Owner | Status |
|---|---|---|---|---|
| T10b.1 | Runbooks: feed down, Groww down, Dhan login failed, Supabase down, ledger mismatch | 4h | Claude | todo |
| T10b.2 | Backups: Supabase PITR, Parquet second copy, monthly restore test | 3h | Claude | todo |
| T10b.3 | Sentry + uptime monitoring + scheduler missed-run alerts | 4h | Claude | todo |
| T10b.4 | Open emergency hedge cash balance at Dhan (₹1–2 L) | 1h | You | todo |
| T10b.5 | Strategy decay check (live vs backtest range) | 4h | Claude | todo |

## M11. Paper trading (8 weeks)

| ID | Task | Est. | Owner | Status |
|---|---|---|---|---|
| T11.1 | Go-paper checklist (all tests green, alerts tested, kill switch tested) | 2h | Claude + You | todo |
| T11.2 | Weekly review during paper period (8×) | 1h each | You + Claude | todo |
| T11.3 | Go / no-go for live | 2h | You | todo |

## M12. Live (manual orders) and later

| ID | Task | Est. | Owner | Status |
|---|---|---|---|---|
| T12.1 | Live with small size, owner approval | — | You | todo |
| T12.2 | Bandit / RL (`RL.md`), after L2 proven | split later | Claude | todo |
| T12.3 | Auto-exit (after 3 months live, `AGENTS.md` §3) | split later | Claude | todo |

## v2. Stock screener and dip-buying assistant (small first build)

Design in `v2/docs/`. Build starts only after the owner approves the documents and makes
the decisions in `v2/docs/PRD.md` section 8.

| ID | Task | Est. | Owner | Status |
|---|---|---|---|---|
| V2.0 | PRD, architecture, design and test plan for owner approval | 4h | Claude | review |
| V2.0b | Approve the documents; decide D1 to D7 (`v2/docs/PRD.md` section 8). Owner said "start coding, frontend first" on 2026-11-17; D1 (the `AGENTS.md` instrument rule) is still open | — | You | doing |
| V2.1 | Scaffold `v2/backend` and `v2/ui`, tooling, health endpoint, one container serving both (CI job for v2 still to add) | 5h | Claude | review |
| V2.2 | Metrics: reference high, falls, recovery, drawdown | 4h | Claude | review |
| V2.3 | Financial checks, stability and evidence scores, "needs data" | 5h | Claude | review |
| V2.4 | Zones and stepped plan, cash / future / combo | 5h | Claude | review |
| V2.5 | Risk check, charges, profit or loss | 5h | Claude | blocked |
| V2.6 | Database: Railway Postgres, migrations, store for runs and ideas (trade tables wait for decision D1) | 5h | Claude | review |
| V2.7 | Price adapter (done: public source) and financials adapter (still a seed file) | 5h | Claude | doing |
| V2.8 | Stock table service and read-only API (done, live); status changes wait for sign-in | 5h | Claude | doing |
| V2.15 | Market-fall screener over about 500 stocks: odds table from past falls, stocks in a deep fall today, daily run, Screener page (rules from the research logged 2026-11-20) | 6h | Claude | review |
| V2.20 | Multi-algo layout (sidebar, All algos page) and Drawdown Reversion redesign: last scanned + Scan now, today's call with Nifty meter, track record, tabs, Buy/Watch/Avoid with score, row opens stock vs Nifty chart with recovery periods shaded, plan, evidence, 3/5/10-year recovery tables, how it moves with Nifty, suggested basket (owner approved mocks, 2026-12-05) | 6h | Claude | review |
| V2.21 | Recommendations: market cap (shares × price, large/mid/small by rank) and money traded a day in crores/lakhs, sortable column headings (press again to reverse), size filter; chart hover shows date, stock price and Nifty; "why it fell" from public numbers, no AI (Nifty and industry median over the same days, latest quarter revenue/profit vs a year earlier, biggest one-day drops with volume, links to NSE and Screener) | 6h | Claude | review |
| V2.22 | Sort by several columns in priority (chips: "Score high first, then Size large first", reverse, remove, reset; heading press sorts by that column alone); Size sort; dropdown arrows drawn inside the box; heading arrows kept next to their label | 2h | Claude | review |
| V2.23 | Fall filter is a range (any % from 20 to 100, two sliders plus presets 20%+, 25%+, 30–50%, 40%+, 50%+) on the exact fall, not the 5-point level; next: owner to approve the audit plan (support levels, reversion odds, red-flag checks, honest backtest) | 1h | Claude | review |
| V2.24 | Research: survivorship (collapsed names added), 5-10 buys a year, support levels, reversion timing and volume, upside by room to old high (BACKTEST_RESULTS.md 2026-12-05). App: daily volume in the price feed; Bounce check per stock (confidence from measured odds of +10% within 3 months, room to old high), support and resistance zones from 2-year turning points drawn on the chart, busiest price band by volume, turning signs shown as information | 6h | Claude | review |
| V2.25 | NSE index database: 28 indices (broad, size, sector, theme) from the official NSE archive files, table index_lists (migration 0004), refreshed weekly, old list kept if NSE fails; GET /api/indices; Index filter on the list and index tags on each stock. Trading (buy/sell, paper P&L page) waits for owner decision D1 (AGENTS.md section 1); logos not started (no official free source) | 4h | Claude | review |
| V2.26 | Company logos: website from Yahoo's company profile, 64px icon from Google's favicon service, stored in the database (table company_logos, migration 0005), kept 30 days, a miss retried after 7 days, old icon kept if a fetch fails; GET /api/logos/{symbol} with a week of browser caching; logo or initials on each recommendation row. Can move to Cloudflare R2 later behind the same Store methods | 3h | Claude | review |
| V2.27 | F&O on each stock: NSE's F&O lot-size file (nsearchives fo_mktlots.csv) kept as one more list ("F&O stocks", group Derivatives) with this month's lot; each row says "F&O · lot N" or "No F&O", and the Index filter can show F&O stocks only. Information only; no orders | 2h | Claude | review |
| V2.28 | The v2 image includes the v1 engine package (fintrade) as a path dependency, so the options agent reuses the tested rule gate, entries, exits, charges and replay engine instead of copying them. Image now builds from the repo root (Railway root /, Dockerfile v2/Dockerfile) | 1h | Claude | review |
| V2.29 | Options paper agent on daily NSE data: conviction (expected move, OI walls, change in OI, credit, liquidity), v1 replay engine for limits/fills/costs, append-only journal, scheduler, kill switch, dashboard, trade detail, learning, data and chat pages (chat without an LLM). Dhan intraday data later | 6h | Claude | review |
| V2.30 | Live charts (KLineChart, Apache-2.0) for Nifty indices and Nifty 500 stocks, 1 min to weekly, with Yahoo history (delayed; Dhan real-time later); 14 indicators with editable settings; Record mode: drag to pick several periods, every indicator value and its settings per bar, CSV, saved recordings (chart_snapshots table) and analysis (compare one value across periods, crossings through 0, rising share, move and worst dip). Study only, sends no orders | 6h | Claude | review |
| V2.19 | One algo only: Drawdown Reversion at /algos/drawdown-reversion; stock list, ideas, trades, algo runs and settings removed (owner's request, 2026-12-05) | 4h | Claude | review |
| V2.18 | Screener odds for any fall depth (5-40% rises, 1-12 months, 95% ranges), past signals with outcomes, market and stock charts | 6h | Claude | review |
| V2.17 | Screener business check (4 years of results), 4- and 12-month odds, saved prices and results for fast scans | 6h | Claude | review |
| V2.16 | Screener confidence (high / medium / low) with plain-word evidence; page notes on every page; click-to-sort table columns | 5h | Claude | review |
| V2.9 | Algo run service, run log, API (read-only ideas, no orders) | 6h | Claude | review |
| V2.10 | Paper broker, trading and portfolio services, API | 6h | Claude | blocked |
| V2.11 | Sign-in and settings API | 4h | Claude | blocked |
| V2.12 | Interface: sign in, stocks, stock detail (built first, on mock data, at the owner's request) | 6h | Claude | review |
| V2.13 | Interface: ideas, trades, algo runs, settings (on mock data) | 6h | Claude | review |
| V2.14 | Scheduler, end-to-end journeys, deploy | 5h | Claude | blocked |

## K1. Koshava app (Angular + PrimeNG web, Python API, one server)

Design mocks approved by the owner on 2026-12-22. Suggests only: sends no orders, holds no
broker keys. Folder `koshava/` (`api/`, `web/`, `contract/enums.json` = shared names and numbers).

| ID | Task | Est. | Owner | Status |
|---|---|---|---|---|
| K1.1 | API: Google ID-token check, signed cookie (30 days idle, renewed after 12 h, 180-day cap), invite list, CSRF header, algo list + detail from `strategies/*/signal.py` (5-min cache), results.json, static app serving, security headers; 100% coverage | 5h | Claude | review |
| K1.2 | Web: Angular 21 + PrimeNG 21 (MIT; 22 needs a license key); landing, sign-in, algo list + tabs (Overview, Trades, Alerts, Rules), entry ticket, all states, dark mode, phone/tablet; 100% coverage | 6h | Claude | review |
| K1.3 | End-to-end tests (Playwright) on the real server, faking only Google and the strategy code | 3h | Claude | review |
| K1.4 | One Docker image; DigitalOcean droplet deploy (`koshava/deploy/`: Compose + Caddy HTTPS + `deploy.sh`), Railway trial expired; owner sets the Google client ID, invite list and session secret | 2h | Claude + You | doing |
