# Intraday option-selling search (research, T4.26)

**Question:** is there an intraday (1 / 5 / 15 / 30-minute) Nifty option-selling algo that wins
consistently and could make 20%+ a year with a stop loss?

**Short answer:** not one that a fair test supports. The one promising idea (expiry-day
momentum spreads, below) makes about **4% a year at 1% risk per trade**. Getting 20% from it
needs about 4.6% risk per trade, which gave a **20% max drawdown** and would break the
owner's weekly, monthly and yearly loss limits. That idea was also found *after* looking at
all the data, so it still needs a forward test.

> Research outside AGENTS.md section 1 (intraday, nearest expiry, expiry day, iron flies).
> Nothing here can be traded until the owner changes those rules in their own commit and it
> passes 8 weeks of paper trading. Past results are not a guarantee.

## Data

- Hugging Face `thetrademarkk/india-index-options-1m` (licence **CC-BY-NC-4.0**: personal
  research only, not a paid product). 1-minute Nifty spot and option prices, all weekly
  expiries, **2021-05-24 to 2026-07-02**, 1,234 usable days. Saved in `data/intraday/`
  (git-ignored).
- Checks (`build.py`): at-the-money call and put both have a fresh price at 09:20 on 99% of
  days; put-call parity gap median about 10 points (normal futures carry); strikes 3% away
  covered on 99% of days. About 20 days fall in missing weekly files and are dropped.
- No bid/ask in the data, so fills use the 1-minute close plus slippage, at four levels.

## What was tested (`search.py`), 130,815 combinations

| Part | Choices |
|---|---|
| Signal (no look-ahead: only bars finished before entry) | EMA 9/21, RSI 14, Supertrend 10/3 on 1/5/15/30-min bars; opening-range break (15, 30 min); move since open; gap; previous day; 20-day trend; each as **trend** or **fade**; plus always-up, always-down |
| Structure | Bull put / bear call spreads (short leg at the money, 0.5% or 1% away; 100 or 200 wide); iron condors (0.5/1/1.5% away, 200 wide); iron flies (200/400 wings). All hedged |
| Entry | 09:20, 09:30, 09:45, 10:00, 10:30, 11:00, 12:00, 13:00, 14:00 |
| Stop | Loss of 0.5x, 1x, 1.5x, 2x the credit, or none (hedge caps the loss) |
| Target | 50% or 80% of credit, or none. Always out by 15:15 |
| Days | All days, expiry day only, non-expiry days |

Costs: STT, exchange, SEBI, stamp, IPFT and GST at the rates in force on each date
(`backend/src/fintrade/core/charges.py`) plus Rs 20 per order. Size: each trade risks 1% of
Rs 50 L at its max loss, so **1 R = 1% of capital**.

## Fair test: walk-forward with a rule fixed before running

Each year from 2023 is traded with the combos chosen only from earlier years. Rule: at least
60 trades, every half-year positive, then rank by t-statistic.

| Fills (slippage per leg per side) | Top pick: 2023 / 2024 / 2025 / 2026 H1 (% of capital) | Total | Max drawdown |
|---|---|---|---|
| Harsh: max(0.5 pt, 1%) | +0.1 / −0.3 / −0.7 / −0.5 | **−1.4%** | 2.2% |
| Realistic: max(0.1 pt, 0.5%) | +0.4 / +0.5 / −0.5 / +0.4 | **+0.9%** | 1.4% |
| Light: max(0.05 pt, 0.25%) | +0.5 / +0.6 / −0.4 / +0.5 | **+1.1%** | 1.3% |
| No costs, no slippage | +0.4 / +1.4 / −0.2 / +0.5 | **+2.2%** | 1.0% |

The rule picked far-away spreads with a **97% win rate** that earn tiny credits; one bad day
(−1 R) wipes out months. That is the classic option-selling trap: high "accuracy", almost no
money. Full tables: `results_<fills>.md`.

What the search says overall (realistic fills):

- **Non-expiry days lose.** Not one at-the-money spread combo on non-expiry days was positive
  over the full period. Selling every day (iron fly or condor, no signal) loses
  0.03–0.13 R per trade after costs.
- Combos that passed the consistency rule were positive the next year 38–64% of the time,
  versus 17–24% for all combos. Consistency helps a little, but most "consistent winners"
  were luck.

## The one idea worth a forward test: expiry-day momentum spread

On **expiry day**, sell an at-the-money credit spread **in the direction the market is
already moving** (bull put spread if up, bear call spread if down). Found after looking at
all data, so treat as a hypothesis, not a result.

Why it is more than one lucky setting: across all 9 entry times and 15 exit rules, the
**trend** version is positive for most signals (30-min RSI 96% of settings, 30-min EMA 87%,
move-since-open 82%, opening range 76%), and the **fade** version is negative for almost all.
It held after the expiry day moved from Thursday to Tuesday (Sep 2025).

Example: 30-min EMA 9/21 direction at 09:45, at-the-money spread 100 wide, stop at 1x credit,
exit 15:15, expiry day only (realistic fills):

| | |
|---|---|
| Trades | 259 (about one a week) |
| Win rate | 60%; average win +0.45 R, average loss −0.47 R |
| Per year (% of capital at 1% risk) | 2021 (Jun–Dec) +7.4, 2022 +5.0, 2023 +0.3, 2024 +3.9, 2025 +0.5, 2026 H1 +4.4 |
| Average | **+4.3% a year** |
| Worst trade / worst month / max drawdown | −1.1% / −2.5% / **−4.4%** |
| Longest losing streak | 5 |
| For 20% a year | 4.6% risk per trade → worst trade about −5%, max drawdown about −20% |

Caveats: chosen with hindsight from 130,815 tries; 2023 and 2025 were nearly flat; part of
the edge is a down-side bias (always selling call spreads on expiry day also made money);
at-the-money expiry-day options move fast, so real stop fills can be worse than the 1-minute
close.

## Reproduce

```bash
cd backend
uv run python ../strategies/intraday_search/build.py
SCENARIO=realistic uv run python ../strategies/intraday_search/search.py
```
