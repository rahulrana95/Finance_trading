# Swing Pilot

*Nifty 50 EMA Two-Way Spread*

**EMA 9/21 crosses in both directions. Up cross with Nifty above its close 20 days ago →
bull put spread 1% below. Down cross with Nifty not above it → bear call spread 1% above.
200 points wide, nearest weekly expiry, hold to expiry, one position at a time.**

Stage: **Research.** It suggests trades and sends no orders. Trend Rider tested better; see
"Compared" below. Before paper trading, the owner must change AGENTS.md §1 in their own commit.

## Run it

After 15:30 IST, from the repo root:

```bash
python3 strategies/nifty50_ema_two_way_spread_swing_pilot/signal.py --units 7500 --credit 20
```

| Input | Does |
|---|---|
| Nifty daily closes | Downloaded automatically (Yahoo), cached in Cross Pilot's `data/` |
| `--units 7500` | Units you trade (default 7,500 → 115 lots of 65) |
| `--credit 20` | Premium you see in the option chain, in points: exact max profit / max loss |
| `--offline` / `--day` / `--year` | Skip the download / replay a day / list every cross in a year |

It shows **ENTER: bull put spread** or **ENTER: bear call spread** with the order (BUY the
hedge first, then SELL), expiry, lots, max profit and loss; or **NO ENTRY** with the reason
and the close that would make the next cross. Live runs go to `logs/signal_log.csv` (append-only).

## Check: the algo reproduces the tested results

```bash
uv run --project backend python strategies/nifty50_ema_two_way_spread_swing_pilot/backtest.py --trades
```

Real NSE prices, all charges, 7,500 units on ₹50 L (`backtest_output.txt`):

| Year | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | Average |
|---|---|---|---|---|---|---|---|---|---|
| Return | +10.9% | +2.7% | +2.8% | +10.0% | +3.6% | +13.1% | +24.2% | +26.7% | +11.8% |

55 trades, 47 won; every year matches `../combo_search/both_ways.md`. Puts: 28 trades, +₹39.0 L.
Calls: 27 trades, +₹8.0 L. Worst trade −₹11.5 L (call side, 9 May 2024).

## Compared

| | Average | Losing years | Worst trade |
|---|---|---|---|
| Trend Rider (EMA + MACD, puts only) | +22.7% | 0 | −₹5.5 L |
| **Swing Pilot (EMA, both ways)** | +11.8% | 0 | −₹11.5 L |
| Up Pilot (EMA, puts only) | +10.3% | 0 | −₹5.5 L |

The call side adds about +1.5% a year but doubles the worst trade, and on its own it lost in
3 of 8 years. Settings chosen with hindsight; not a guarantee.

## Rule conflicts (AGENTS.md §1, as written today)

Expiry under 6 days, short delta about 0.2–0.3 (limit 0.12), and one loss at 7,500 units is
far over the ₹50K weekly limit. Only the owner can change these. Then 8 weeks of paper first.
