# Decisions Log

Owner decisions, newest first. Each one is reflected in the doc named.

## 2026-11-17: v2 build order

Owner decision, in conversation: start coding v2 with the **interface first, on mock
data, and deploy it**; then build the backend routes one at a time and switch each screen
from mock to live as its route lands. This reorders the tasks in `v2/docs/DESIGN.md`
section 8 (V2.12 and V2.13 before V2.1 to V2.11). The interface talks only to the `Api`
interface in `v2/ui/src/api/`, so each route replaces one mock method.

The mock places no orders and connects to no broker. Decision D1 in `v2/docs/PRD.md`
(the `AGENTS.md` rule limiting the project to Nifty 50 options) is still the owner's to
make before any v2 trading code, paper included, is written in the backend.

## 2026-11-17: app stack and hosting

Owner decision, in conversation:

- **One app on Railway.** A single always-on Python service runs the API, the scheduler
  (5-minute loop, daily backfill, quarterly screen) and serves the built interface. No
  separate Vercel deployment and no server-side rendering.
- **Backend:** typed Python (FastAPI, Pydantic, mypy strict).
- **Interface:** React with TypeScript, built as a single-page app and served by the
  Python service.
- **One algo at a time (owner decision, 2026-12-05):** the app now holds only Drawdown
  Reversion, at `/algos/drawdown-reversion`; each later algo gets its own page under `/algos/`.
  The stock list, ideas, trades, algo runs and settings pages were removed. Their database
  tables (runs, ideas) are left in place, unused, so no stored data was deleted.
- **Database:** Railway Postgres, in the same project as the app (owner decision, 2026-11-19;
  replaces Supabase for v2). Plain Postgres, so moving later is a copy. Sign-in is still to
  be chosen: it no longer comes with the database.

This replaces the earlier "UI on Vercel with same-domain `/api` proxy" line below.
`ARCHITECTURE.md` still describes the Vercel layout and needs updating when the UI
milestone (M8) starts.

Still open, owner to decide:

- **Broker** for data and orders (Zerodha Kite Connect, or Dhan + Groww as decided earlier).
- **Instruments.** `AGENTS.md` section 1 locks trading to Nifty 50 index options. The
  share-plus-futures research in `research/2026-11-market-moves/` is research only until
  the owner changes that rule in their own commit.

## 2026-10-24: backtest engine (T4.0)

Own small replay engine for the daily backtest, not NautilusTrader. Reasons: NautilusTrader
models option contracts and Greeks, but its options support is crypto- and live-oriented
and nothing documents option backtests on custom daily bars; Indian specifics (STT, per-
expiry lot sizes, holiday-moved expiries) are already built and tested in `core/`. A small
replay loop calling the same `core/` functions gives backtest / live parity directly.
Revisit NautilusTrader when moving to 1-minute data and live trading.
Sources: https://nautilustrader.io/docs/latest/concepts/options/

## 2026-10-24: loss-limit definitions (PENDING owner confirmation)

How `core/risk/budget.py` reads the AGENTS.md §1 loss limits:
- Equity = cumulative realized P&L + open mark-to-market
- Weekly loss = equity now − equity at end of previous ISO week (Mon–Sun); hit at −1% of capital
- Monthly / yearly drawdown = peak equity since previous month / year end (incl. that level)
  − equity now; hit at 3% / 5% of capital
- Reaching a limit exactly counts as hit
- Remaining monthly budget for new risk = 3% − realized drawdown this month, capped by
  what is left of the yearly 5%; open positions count by worst-case max loss

## 2026-10-24: backtest go / no-go bar

Accepted as proposed (`ARCHITECTURE.md` §12): after all costs, walk-forward across all years:
≥ 12% return in most years and never below 0%; max drawdown ≤ 5% every year; worst month
≥ −3%; ≥ 100 trades; deflated Sharpe positive at 95%; beats "always iron condor" and cash.
If the rules-only strategy fails this bar, we change the strategy before building more.

## 2026-10-24: open-questions round

| # | Topic | Decision | Doc |
|---|---|---|---|
| 1 | Credit vs hedge width | Backtest picks width (100/150/200) and minimum credit (5–15% of width) | `RULES.md` §3 |
| 2 | Cash for 50:50 rule | ₹10 L+ cash available | `GOAL.md` |
| 3 | Collateral / broker | MFs pledged on **Groww**. Trades placed on Groww; **Dhan for data only** | `ARCHITECTURE.md` §1b |
| 4 | Exits while away | Broker stop-loss orders after every entry + repeated voice calls | `ARCHITECTURE.md` §1b |
| 5 | Broker stop type | Per-leg SL-limit on short legs at ~2.5–3× entry (multiple from backtest); engine checks the true spread stop every minute | `RULES.md` §4 |
| 6 | Strategy parameters | Backtest decides all (profit target, delta, MACD use, VIX bands, delta band); owner approves before paper | `RULES.md` |
| 7 | Historical data | Research sources, then owner picks | Open |
| 8 | Accounts | Railway Pro ✅, Supabase Pro ✅. Still needed: domain, Telegram bot | `ARCHITECTURE.md` §7 |
| 9 | Dhan daily login | Automate with TOTP if Dhan allows; else manual by 08:15 | `ARCHITECTURE.md` §1b |
| 10 | Paper trading | **8 weeks** before real money | `AGENTS.md` §3 |
| 11 | Review labels | Two labels: outcome (P&L) and process (rules + reasoning) | `ML.md`, UI |
| 12 | Tax | Has a CA; system exports yearly P&L, turnover and charges, shows after-tax returns | UI |
| 13 | Multi-user | **Personal use only** | `SCALING.md` (deferred) |
| 14 | Auto-execution | After 3 months of manual live trading with no failures; auto-exits first | `AGENTS.md` §3 |

## Earlier decisions

- Nifty 50 weekly options, next week's expiry only, defined risk only, short delta ≤ 0.12
- Trading capital ₹50 L; 40% stretch / 10% minimum per year; ≤ 1% profit target per week
- Loss limits: 1% / week, 3% / month, 5% / year
- Daily decision at 10:00; stops checked every minute; manual order placement
- Backend on Railway, UI on Vercel with same-domain `/api` proxy, Supabase (Postgres, Google login, Realtime)
- Long-term goal ₹50 Cr; never a reason to raise risk limits
