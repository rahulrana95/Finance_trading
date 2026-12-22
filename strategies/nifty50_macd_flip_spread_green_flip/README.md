# Green Flip

*Nifty 50 MACD Flip Spread*

**When Nifty's daily MACD histogram closes green after red, sell a hedged bull put spread in
the next weekly expiry and hold it to expiry. Red flips are not traded.**

Stage: **Research, paper candidate.** It suggests trades and sends no orders. Before paper
trading, the owner must change AGENTS.md §1 in their own commit (see "Rule conflicts").

## Run it

After 15:30 IST on a trading day, from the repo root:

```bash
python3 strategies/nifty50_macd_flip_spread_green_flip/signal.py
```

| Option | Does |
|---|---|
| `--offline` | Skip the download, use the cached data as it is |
| `--day 2026-10-13` | Replay a past day |
| `--at 25900` | "What if today closes at 25,900?", a check near 15:15 (not logged) |
| `--history 10` | The last 10 green flips and how they did |

When there is no flip, it prints the close that would turn the next bar green.
Each live run adds one line to `logs/signal_log.csv` (append-only, never edit it).

## Rules

1. **Signal:** MACD (12, 26, 9) on Nifty 50's daily close. The histogram bar **closes**
   green after a red bar. Act only at that day's close. A bar that turns green during the
   day is not enough (in 2026, 9 of 23 intraday flips closed back).
2. **Green flip → bull put spread**, next weekly expiry.
   - Safer: sell the put 2% below the close.
   - Plan: sell the put 1% below (the sizing study in `../portfolio_2026/`).
   - Hedge: buy the put 200 points further down.
3. **Only above the 50-day average.** **Size:** `--risk RUPEES` and `--credit POINTS`.
4. **Red flip → no entry.** Bear call spreads on red flips lost money in the tests.
5. **No entry** if the data is stale or missing.
6. **Hold to expiry.** The hedge is the stop.
7. Check event weeks yourself (Budget, RBI policy, election results); the code does not.

## Past record (2016–2026, Nifty price only, flip close to next weekly expiry)

| | 🟢 Green flip: put spread | 🔴 Red flip: call spread |
|---|---|---|
| Signals | 103 | 104 |
| Short 2% away never touched | 97 (94%) | 87 (84%) |
| ATM: expiry close on the right side | 65 (63%) | 50 (48%), so not traded |
| Average result at expiry | +0.31% | −0.23% |
| Worst move against | 4.65% (31 Mar 2020) | 9.25% (19 Sep 2019) |

About 9 to 10 green flips a year; green flips made money in 10 of 11 years. Price only:
premiums, fills and costs are not in these numbers. The years are in
[results/results_close_2016_2026.md](results/results_close_2016_2026.md); the 2026 study
with morning entries and false starts is in [results/results_2026.md](results/results_2026.md).
For 2016–2018, Thursday stands in for the weekly expiry (weekly Nifty options began in 2019).

## Rule conflicts (AGENTS.md §1, as written today)

- New entries need an expiry at least 6 days away. This setup often has 1 to 6.
- Short delta must be 0.12 or less. ATM shorts are about 0.5; 2% away is often above 0.12.

Only the owner can change these, in a commit they make. Then: paper first, 8 weeks.

## Folder

| Path | What |
|---|---|
| `signal.py` | The runnable setup |
| `logs/signal_log.csv` | Every live run, append-only |
| `research/macd_flip.py` | One year: morning and close entries, false starts |
| `research/yearly.py` | Close entries, each year 2016–2026, safe-at-X% check |
| `results/` | Study outputs |

Data and helpers are shared with [../nifty50_9_21_ema_cross_spread_cross_pilot/](../nifty50_9_21_ema_cross_spread_cross_pilot/)
(its `data/` CSVs, download and expiry calendar).
