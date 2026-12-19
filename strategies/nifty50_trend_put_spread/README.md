# Nifty 50 Trend Put Spread

**Both signals, put side only, with a 20-day trend check. When Nifty's EMA 9 crosses above
EMA 21, or the daily MACD histogram closes green after red, and Nifty is above where it was
20 trading days ago: sell a bull put spread 1% below in the nearest weekly expiry, 200
points wide, and hold to expiry.**

This is the best combination found in [../combo_search/](../combo_search/) (5,184
combinations on real NSE option prices, 2019–2026). `backtest.py` runs this script's own
decision code day by day and reproduces those results exactly (see below).

Stage: **Research, paper candidate.** It suggests trades and sends no orders. Before paper
trading, the owner must change AGENTS.md §1 in their own commit (see "Rule conflicts").

## Run it

Once a day, **after 15:30 IST** (the signal uses the day's closing price), from the repo root:

```bash
python3 strategies/nifty50_trend_put_spread/signal.py --units 7500 --credit 20
```

| Input | Does |
|---|---|
| Nifty daily closes | Downloaded automatically (Yahoo), cached in `../nifty50_9_21_ema_cross_spread/data/` |
| `--units 7500` | Units you trade (default 7,500 → 115 lots of 65) |
| `--credit 20` | Premium you see in the option chain, in points: gives exact max profit / max loss |
| `--offline` | Skip the download, use the cached data |
| `--day 2026-11-02` | Replay a past day |
| `--year 2025` | Every up signal in a year, and what the rules decided |

Each live run adds one line to `logs/signal_log_v2.csv` (append-only, never edit it).
`logs/signal_log.csv` holds runs of the earlier 50-day-average version.

## What it shows

- **NO ENTRY** with the reasons (no signal, trend not up, position still open, stale data)
  and **Watch** levels: the close that would make an EMA cross or a MACD green flip.
- **ENTER: bull put spread** with the order: BUY the lower put (hedge) first, then SELL the
  put 1% below, expiry date, lots and units, max profit and max loss for your credit, and
  the event-week warnings.

## Rules

1. **Signal** at the day's close: EMA 9/21 up cross, or MACD (12, 26, 9) histogram closes
   green after red. Both on one day is one trade.
2. **Trend check:** close above the close 20 trading days earlier. Only the put side.
3. **Trade:** sell the put 1% below the close (rounded down to 50), buy the put 200 points
   lower, nearest weekly expiry, hold to expiry. The hedge caps the loss.
4. **One position at a time:** no new entry until the open one expires.
5. **No entry** on stale or missing data.
6. Check Budget, RBI policy and election-result weeks yourself.

## Check: the algo reproduces the tested results

```bash
uv run --project backend python strategies/nifty50_trend_put_spread/backtest.py --trades
```

Real NSE prices, fills at the worse of settle/close less a 2.5% half-spread and a tick, all
charges, STT on exercise; 7,500 units on ₹50 L. Full output: `backtest_output.txt`.

| Year | Trades | Won | ROI on ₹50 L | Combo search | Worst trade |
|---|---|---|---|---|---|
| 2019 | 8 | 8 | +20.2% | +20.2% ✔ | +₹5K |
| 2020 | 12 | 12 | +43.0% | +43.0% ✔ | +₹15K |
| 2021 | 9 | 8 | +27.9% | +27.9% ✔ | −₹63K |
| 2022 | 6 | 5 | +6.4% | +6.4% ✔ | −₹5.54 L |
| 2023 | 5 | 5 | +4.7% | +4.7% ✔ | +₹5K |
| 2024 | 11 | 11 | +33.4% | +33.4% ✔ | +₹48K |
| 2025 | 12 | 12 | +29.2% | +29.2% ✔ | +₹14K |
| 2026 | 8 | 7 | +16.7% | +16.7% ✔ | −₹1.22 L |

71 trades, 68 won. A full loss (Nifty below the hedge at expiry) is about −₹13–14 L at
7,500 units; it did not happen in these 8 years, but it can.

**Honest reading:** these settings were picked after seeing 2019–2026, so they look better
than they will be. The walk-forward test in the combo search (choose on past years only,
then trade the next year) gave about +7.6% a year, 0 of 6 years at 20%. Not a guarantee.

## Rule conflicts (AGENTS.md §1, as written today)

- New entries need an expiry at least 6 days away. This setup uses 1 to 6.
- Short delta must be 0.12 or less. 1% away is about 0.2 to 0.3.
- Weekly loss limit ₹50K, monthly 3%, yearly 5%: one losing trade at 7,500 units exceeds them.

Only the owner can change these, in a commit they make. Then: paper first, 8 weeks.

## Folder

| Path | What |
|---|---|
| `signal.py` | The daily algo (uses the two strategy folders' signal code and data) |
| `backtest.py` | Runs `signal.py`'s `decide()` on 2019–2026 real option prices and checks the results |
| `backtest_output.txt` | Last backtest output, every trade |
| `logs/` | Every live run, append-only |
