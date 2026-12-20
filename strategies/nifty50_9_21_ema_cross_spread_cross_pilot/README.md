# Cross Pilot

*Nifty 50 9-21 EMA Cross Spread*

**When Nifty's EMA 9 crosses EMA 21 on the daily close, sell a hedged option spread on the
side the cross points to, in the next weekly expiry, and hold it to expiry.**

Stage: **Research, paper candidate.** It suggests trades and sends no orders. Before paper
trading, the owner must change AGENTS.md §1 in their own commit (see "Rule conflicts").

## Run it

After 15:30 IST on a trading day, from the repo root:

```bash
python3 strategies/nifty50_9_21_ema_cross_spread_cross_pilot/signal.py
```

| Option | Does |
|---|---|
| `--offline` | Skip the download, use `data/` as it is |
| `--day 2026-11-02` | Replay a past day |
| `--history 10` | The last 10 signals and how they did |

Each live run adds one line to `logs/signal_log.csv` (append-only, never edit it).

## Rules

1. **Signal:** EMA 9 crosses EMA 21 on Nifty 50's daily close. Act only on the cross day.
2. **Up cross → bull put spread**, next weekly expiry.
   - Safer: sell the put 2.5% below the close.
   - Plan: sell the put 1% below (the sizing study in `../portfolio_2026/`).
   - Hedge: buy the put 200 points further down.
3. **Up cross only above the 50-day average.** **Down cross → no entry** by default (call
   spreads lost money in 5 of 11 years); `--allow-calls` shows the old bear call spread.
4. **Size:** `--risk RUPEES` (default 50,000) and `--credit POINTS` give the lot count.
5. **No entry** if India VIX rose more than 10% over 5 trading days, or data is stale or missing.
6. **Hold to expiry.** The hedge is the stop.
7. Check event weeks yourself (Budget, RBI policy, election results); the code does not.

## Past record (2016–2026, Nifty price only, cross close to next weekly expiry)

| | Up cross: put spread | Down cross: call spread |
|---|---|---|
| Signals | 51 | 51 |
| Short 2.5% away never touched | 47 (92%) | 47 (92%) |
| ATM: expiry close on the right side | 36 (71%) | 19 (37%), so not traded |
| Worst move against | 3.22% | 9.38% (Budget week 2021) |

About 9 signals a year. Price only: premiums, fills and costs are not in these numbers. The
one option-price replay (2026, 2.5% away) earned ₹3,922 per lot for the year against about
₹12,900 of risk per trade, so the strike distance and costs decide whether this pays.
Details: [research/FINDINGS.md](research/FINDINGS.md).

## Rule conflicts (AGENTS.md §1, as written today)

- New entries need an expiry at least 6 days away. This setup often has 1 to 4.
- Short delta must be 0.12 or less. ATM shorts are about 0.5.

Only the owner can change these, in a commit they make. Then: paper first, 8 weeks.

## Folder

| Path | What |
|---|---|
| `signal.py` | The runnable setup |
| `data/` | Cached Nifty 50 and India VIX daily closes (Yahoo, unofficial), 2015 onwards |
| `logs/signal_log.csv` | Every live run, append-only |
| `research/` | The studies behind the rules, and `FINDINGS.md` |
| `results/` | Study outputs (yearly report, filters, touch tables, 2026 option replay) |
