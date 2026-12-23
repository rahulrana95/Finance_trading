# Trend Rider

*Nifty 50 Trend Put Spread*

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
python3 strategies/nifty50_trend_put_spread_trend_rider/signal.py --units 7500 --credit 20
```

| Input | Does |
|---|---|
| Nifty daily closes | Downloaded automatically (Yahoo), cached in `../nifty50_9_21_ema_cross_spread_cross_pilot/data/` |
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
5. **Minimum credit (added 2026-12-20):** skip the trade if the credit (sold put price minus
   bought put price) is under **10 points**. These are mostly entries the day before expiry:
   17 such trades in 2019–2026 made about ₹22K each while risking about ₹13 L each.
   Pass `--credit` with the live credit and the script says NO ENTRY when it is under 10.
6. **No entry** on stale or missing data.
7. Check Budget, RBI policy and election-result weeks yourself.

## Check: the algo reproduces the tested results

```bash
uv run --project backend python strategies/nifty50_trend_put_spread_trend_rider/backtest.py --trades
```

Real NSE prices, fills at the worse of settle/close less a 2.5% half-spread and a tick, all
charges, STT on exercise; 7,500 units on ₹50 L. Full output: `backtest_output.txt`.

With rule 5 (the default):

| Year | Trades | Won | ROI on ₹50 L | Worst trade |
|---|---|---|---|---|
| 2019 | 5 | 5 | +18.5% | +₹95K |
| 2020 | 9 | 9 | +41.3% | +₹85K |
| 2021 | 8 | 7 | +27.3% | −₹63K |
| 2022 | 6 | 5 | +6.4% | −₹5.54 L |
| 2023 | 2 | 2 | +3.4% | +₹83K |
| 2024 | 10 | 10 | +32.4% | +₹85K |
| 2025 | 10 | 10 | +28.0% | +₹78K |
| 2026 | 4 | 4 | +16.7% | +₹1.50 L |

54 trades, 52 won, +21.8% a year on average (vs 71 trades, +22.7% without rule 5).
`--no-credit-rule` reproduces the combo search exactly (2019 +20.2%, 2020 +43.0%, 2021
+27.9%, 2022 +6.4%, 2023 +4.7%, 2024 +33.4%, 2025 +29.2%, 2026 +16.7%; 71 trades, 68 won).
A full loss (Nifty below the hedge at expiry) is about −₹13–14 L at 7,500 units; it did
not happen in these 8 years, but it can. The rule-5 threshold was set after looking at
these trades, so treat it as a risk choice, not extra proof.

**Honest reading:** these settings were picked after seeing 2019–2026, so they look better
than they will be. The walk-forward test in the combo search (choose on past years only,
then trade the next year) gave about +7.6% a year, 0 of 6 years at 20%. Not a guarantee.

## Audit (`audit.py`, output in `audit_output.txt`)

**The code is correct.** It shows no look-ahead (`decide()` gives the same answer with or without later data), the strikes match the daily script on all 71 trades, the prices are valid (close vs settle within 20% on every short leg; the bhavcopy's underlying equals our Nifty close), and liquidity is fine (115 lots was under 5% of the short leg's day volume every time).

**The results are biased upward:**

1. **Picked with hindsight:** best of 5,184 combos on the same years. The walk-forward check gave about +7.6% a year.
2. **Signal and fill use the same close:** in real life you trade at 15:20–15:25, before the close is known. One day late lost money in 3 of 8 years.
3. **Too few losses to prove an edge:** 3 losses in 71 trades (4.2%; the 95% range is 1.4–11.7%). Break-even with full losses is about 9.7%, inside that range.
4. **Slippage:** each extra point per leg costs about 1.4% a year (+22.7% → +20.0% at 1 point).
5. **Thin margins:** 5 of 71 expiries closed below the short strike, and 3 more within 25 points above it.

## Nearby settings: plateau or lucky peak? (`neighbours.py`, output in `neighbours_output.md`, T4.40)

`neighbours.py` re-runs the backtest with nearby settings (36 combinations):
- sell 0.75, 1, 1.25 or 1.5% below
- 150, 200 or 250 points wide
- trend check of 15, 20 or 25 days

| Trend check | Settings with a losing year | Worst year | Worst trade |
|---|---|---|---|
| 15 days | 8 of 12 | −12% to −33% | −₹10–18 L |
| **20 days (chosen)** | **0 of 12** | **−0.7% to +6.8%** | **−₹6.1 L at worst** |
| 25 days | 11 of 12 | −10% to −33% | −₹10–18 L |

- **Distance and width are a plateau.** All 36 settings averaged +9.6% to +28.7% a year (median
  +15.9%), so they all make money over 8 years.
- **"No losing year" is a lucky peak** that hangs on the exact 20-day trend check. At 1% and 200
  wide, the 15- and 25-day versions took trades on **16 Feb 2023** (−₹13.6 L) and
  **21 Aug 2025** (−₹14.0 L). Both were full losses that the 20-day version happened to skip.
  With either loss, that year would have been about −20%.
- **Expect** a positive average over many years, but losing years of −15% to −30% at 7,500 units.
  The walk-forward estimate stays about +7.6% a year.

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
| `audit.py`, `audit_output.txt` | Bias and robustness checks |
| `logs/` | Every live run, append-only |
