# Up Pilot

*Nifty 50 EMA Up Spread*

**EMA 9 crosses above EMA 21 and Nifty is above its close 20 trading days earlier → bull put
spread: sell the put 1% below, buy the put 200 points lower, nearest weekly expiry, hold to
expiry, one position at a time. Down crosses are not traded.**

It is [Swing Pilot](../nifty50_ema_two_way_spread_swing_pilot/) with the call side off, and
the EMA half of [Trend Rider](../nifty50_trend_put_spread_trend_rider/).

Stage: **Research.** It suggests trades and sends no orders. Before paper trading, the owner
must change AGENTS.md §1 in their own commit.

## Run it

```bash
python3 strategies/nifty50_ema_up_spread_up_pilot/signal.py --units 7500 --credit 20
```

Same inputs and output as Swing Pilot (`--units`, `--credit`, `--offline`, `--day`, `--year`).
Live runs go to `logs/signal_log.csv` (append-only).

## Check: the algo reproduces the tested results

```bash
uv run --project backend python strategies/nifty50_ema_up_spread_up_pilot/backtest.py --trades
```

| Year | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | Average |
|---|---|---|---|---|---|---|---|---|---|
| Return | +9.6% | +15.2% | +15.3% | +2.3% | +0.0% | +15.1% | +10.6% | +14.3% | +10.3% |

30 trades, 28 won, every year matches `../combo_search/both_ways.md`. Worst trade −₹5.5 L
(8 Jul 2022). About 4 trades a year, so few chances and a thin record: 2 losses in 30
trades can't prove an edge. Trend Rider (+22.7%) adds the MACD signal and trades about
twice as often. Settings chosen with hindsight; not a guarantee.

## Rule conflicts (AGENTS.md §1, as written today)

Expiry under 6 days, short delta about 0.2–0.3 (limit 0.12), one loss at 7,500 units far
over the ₹50K weekly limit. Owner's change and 8 weeks of paper first.
