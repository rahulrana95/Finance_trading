# Cross Pilot (Nifty 50 9-21 EMA Cross Spread): research findings

Task T4.9. Study only: no orders, no rules changed. Small sample (12 crosses in one year): read it as a description of 2026, not as odds.

- Data: `../data/nifty50_daily.csv`, Yahoo Finance daily bars (unofficial), 2 Jan 2015 to 18 Dec 2026. The year before each studied year warms up the EMAs. The 27 Aug 2026 bar matches Groww's chart.
- EMAs on closes, TradingView style. A cross is only known at that day's close, so two entries are tested: the cross day's close and the next day's open.
- "Against" is the deepest move against the cross (below entry for an up cross, above it for a down cross). "With" is the best move in its favour. A positive "With" on a down cross means price never went below entry.
- Window A ends at the next Tuesday's close (weekly expiry). Window B ends at the close of the day the EMAs cross back.
- Rerun: `python3 ema_cross.py`. To refresh the data, download the bars again and overwrite the CSV.


## Scripts

- `ema_cross.py`: moves after each 2026 cross (below).
- `report.py [pct]`: the readable yearly report, `../results/report.md` (Option A until the EMAs cross again, Option B until the next weekly expiry, with the move against for each).
- `../signal.py`: **the runnable setup.** Refreshes Nifty and India VIX from Yahoo, then says ENTER or NO ENTRY for the latest day with strikes, expiry and the past record. Rules are in its header. `--offline`, `--day YYYY-MM-DD` to replay, `--history N` for recent signals. Every live run adds a line to `../logs/signal_log.csv` (append-only). Suggests only, sends no orders.
- `filters.py`: Option B warning signs (moves over 1% against) and direction at expiry for an ATM spread, rules picked on 2016–2021 and checked on 2022–2026. Results: `../results/filters.md`. Uses `../data/india_vix_daily.csv` (Yahoo).
- `touch_check.py [pct] [years]`: price only. Did Nifty touch a level pct% against the cross before expiry? Versions A (next weekly expiry), A6 (first expiry 6+ days away, today's rule) and B (reset at every expiry until the cross back). Weekly expiry is Thursday until 31 Aug 2025 and Tuesday after that. Results: `../results/touch_2_5pct.md`.
- `option_sell.py BHAV_ROOT`: the same trades as hedged spreads (sell 2.5% away, buy 200 points further, 1 lot) priced on NSE's daily F&O files with the engine's fills and all charges. 2026 only so far. Results: `../results/option_sell_2026.md`. The NSE files are not committed; get them with `uv run --project backend python -m fintrade.services.bhavcopy_download --start 2026-01-01 --end 2026-12-18 --root <folder>`.

## Findings, price only, 2.5% away (data to 18 Dec 2026)

Each year counts the crosses that happened in it. 2015 bars only warm up the EMAs. Nifty weekly options started in Feb 2019; for 2016 to 2018 a Thursday "weekly expiry" is a stand-in.

| Year | A: next weekly expiry | A6: expiry 6+ days away | B: roll until cross back (weeks) |
|---|---|---|---|
| 2016 | 3 of 5 (60%) | 3 of 5 (60%) | 46 of 56 (82%) |
| 2017 | 8 of 9 (89%) | 8 of 9 (89%) | 63 of 66 (95%) |
| 2018 | 8 of 8 (100%) | 7 of 8 (88%) | 51 of 55 (93%) |
| 2019 | 10 of 10 (100%) | 8 of 10 (80%) | 54 of 62 (87%) |
| 2020 | 5 of 6 (83%) | 5 of 6 (83%) | 42 of 58 (72%) |
| 2021 | 5 of 7 (71%) | 4 of 7 (57%) | 43 of 51 (84%) |
| 2022 | 11 of 12 (92%) | 10 of 12 (83%) | 54 of 68 (79%) |
| 2023 | 8 of 9 (89%) | 8 of 9 (89%) | 60 of 63 (95%) |
| 2024 | 11 of 11 (100%) | 10 of 11 (91%) | 46 of 54 (85%) |
| 2025 | 13 of 13 (100%) | 11 of 13 (85%) | 54 of 58 (93%) |
| 2026 | 12 of 12 (100%) | 10 of 12 (83%) | 51 of 58 (88%) |
| **All** | **94 of 102 (92%)** | **84 of 102 (82%)** | **564 of 649 (87%)** |

- A touched 8 times: 23 May 2016 (+4.55%), 29 Sep 2016 (+2.51%), 15 Dec 2017 (−2.50%), 18 May 2020 (+4.03%), 29 Jan 2021 (+9.38%, Budget week), 29 Apr 2021 (−3.21%), 21 Apr 2022 (−2.90%), 16 Feb 2023 (−3.22%).
- 2024 to 2026 (36 of 36) was the best stretch in eleven years, not the usual.
- Worst moves against, all years: A up −3.22%, down +9.38%; B up −7.54%, down +10.64%.
- The 2026 option-price replay (`../results/option_sell_2026.md`): A won 12 of 12 but earned ₹3,922 per lot for the year against about ₹12,900 of risk per trade; A6 lost ₹17,311; B lost ₹3,768.
- A breaks AGENTS.md §1 today (new entries need an expiry 6+ days away). Only the owner can change that rule, in their own commit, and then it starts in paper for 8 weeks.

# Nifty 50 daily, EMA 9 / EMA 21 crosses in 2026 (data to 2026-12-18)

## Entry at the close of the cross day

| Cross day | Dir | Entry | Next Tue | Against till Tue | With till Tue | At Tue close | Came back to entry? | Cross back | Days | Against till cross back | With till cross back | At cross back |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-01-09 | down | 25,683.30 | 2026-01-13 | +0.84% | -0.82% | +0.19% | yes | 2026-02-09 | 19 | +2.56% | -3.91% | +0.72% |
| 2026-02-09 | up | 25,867.30 | 2026-02-10 | +0.00% | +0.47% | +0.26% | no | 2026-02-20 | 9 | -1.91% | +0.55% | -1.14% |
| 2026-02-20 | down | 25,571.25 | 2026-02-24 | +0.78% | -0.95% | -0.57% | yes | 2026-02-23 | 1 | +0.78% | +0.15% | +0.55% |
| 2026-02-23 | up | 25,713.00 | 2026-02-24 | -1.50% | -0.28% | -1.12% | yes | 2026-02-24 | 1 | -1.50% | -0.28% | -1.12% |
| 2026-02-24 | down | 25,424.65 | 2026-03-02 | +0.90% | -3.23% | -2.20% | yes | 2026-04-15 | 31 | +0.90% | -12.75% | -4.69% |
| 2026-04-15 | up | 24,231.30 | 2026-04-21 | -0.56% | +1.53% | +1.43% | yes | 2026-05-12 | 18 | -3.64% | +1.53% | -3.52% |
| 2026-05-12 | down | 23,379.55 | 2026-05-19 | +1.97% | -0.50% | +1.02% | yes | 2026-06-17 | 25 | +3.12% | -1.32% | +3.02% |
| 2026-06-17 | up | 24,085.70 | 2026-06-23 | -1.25% | +0.43% | -1.09% | yes | 2026-07-24 | 26 | -1.99% | +1.85% | -1.32% |
| 2026-07-24 | down | 23,767.45 | 2026-07-28 | +1.15% | +0.52% | +0.92% | yes | 2026-07-29 | 3 | +2.17% | +0.52% | +2.03% |
| 2026-07-29 | up | 24,250.20 | 2026-08-04 | -0.26% | +2.16% | +1.50% | yes | 2026-08-19 | 15 | -0.93% | +2.16% | -0.71% |
| 2026-08-19 | down | 24,078.30 | 2026-08-25 | +1.06% | +0.15% | +1.06% | yes | 2026-11-02 | 50 | +1.25% | -7.88% | -2.65% |
| 2026-11-02 | up | 23,440.80 | 2026-11-03 | +0.00% | +1.58% | +1.58% | no | open | 32 | +0.00% | +11.56% | +9.76% (so far) |

**Up crosses (EMA 9 above 21)** — 6 with a finished Tuesday window, 5 finished by a cross back
- Till next Tuesday: against avg -0.59%, median -0.41%, worst -1.50%; Tuesday close avg +0.43%; came back to entry 4 of 6
- Till cross back: against avg -1.99%, worst -3.64%; best in favour avg +1.16%; at cross back avg -1.56% (in its favour 0 of 5); held avg 13.8 trading days (19 calendar)

**Down crosses (EMA 9 below 21)** — 6 with a finished Tuesday window, 6 finished by a cross back
- Till next Tuesday: against avg +1.12%, median +0.98%, worst +1.97%; Tuesday close avg +0.07%; came back to entry 6 of 6
- Till cross back: against avg +1.80%, worst +3.12%; best in favour avg -4.20%; at cross back avg -0.17% (in its favour 2 of 6); held avg 21.5 trading days (33 calendar)

## Entry at the next day's open

| Cross day | Dir | Entry | Next Tue | Against till Tue | With till Tue | At Tue close | Came back to entry? | Cross back | Days | Against till cross back | With till cross back | At cross back |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-01-09 | down | 25,669.05 | 2026-01-13 | +0.90% | -0.76% | +0.25% | yes | 2026-02-09 | 19 | +2.62% | -3.86% | +0.77% |
| 2026-02-09 | up | 25,922.65 | 2026-02-10 | -0.20% | +0.26% | +0.05% | yes | 2026-02-20 | 9 | -2.12% | +0.33% | -1.36% |
| 2026-02-20 | down | 25,678.40 | 2026-02-24 | +0.36% | -1.37% | -0.99% | yes | 2026-02-23 | 1 | +0.36% | -0.27% | +0.13% |
| 2026-02-23 | up | 25,641.80 | 2026-02-24 | -1.23% | +0.00% | -0.85% | yes | 2026-02-24 | 1 | -1.23% | +0.00% | -0.85% |
| 2026-02-24 | down | 25,512.60 | 2026-03-02 | +0.55% | -3.56% | -2.54% | yes | 2026-04-15 | 31 | +0.55% | -13.05% | -5.02% |
| 2026-04-15 | up | 24,385.20 | 2026-04-21 | -1.19% | +0.89% | +0.78% | yes | 2026-05-12 | 18 | -4.25% | +0.89% | -4.12% |
| 2026-05-12 | down | 23,362.45 | 2026-05-19 | +2.04% | -0.43% | +1.09% | yes | 2026-06-17 | 25 | +3.19% | -1.25% | +3.10% |
| 2026-06-17 | up | 24,073.80 | 2026-06-23 | -1.20% | +0.48% | -1.04% | yes | 2026-07-24 | 26 | -1.94% | +1.90% | -1.27% |
| 2026-07-24 | down | 23,928.40 | 2026-07-28 | +0.47% | -0.15% | +0.24% | yes | 2026-07-29 | 3 | +1.48% | -0.15% | +1.34% |
| 2026-07-29 | up | 24,249.55 | 2026-08-04 | -0.26% | +2.16% | +1.51% | yes | 2026-08-19 | 15 | -0.92% | +2.16% | -0.71% |
| 2026-08-19 | down | 24,225.45 | 2026-08-25 | +0.45% | -0.45% | +0.45% | yes | 2026-11-02 | 50 | +0.63% | -8.44% | -3.24% |
| 2026-11-02 | up | 23,582.25 | 2026-11-03 | -0.42% | +0.97% | +0.97% | yes | open | 32 | -0.42% | +10.89% | +9.10% (so far) |

**Up crosses (EMA 9 above 21)** — 6 with a finished Tuesday window, 5 finished by a cross back
- Till next Tuesday: against avg -0.75%, median -0.80%, worst -1.23%; Tuesday close avg +0.24%; came back to entry 6 of 6
- Till cross back: against avg -2.09%, worst -4.25%; best in favour avg +1.06%; at cross back avg -1.66% (in its favour 0 of 5); held avg 13.8 trading days (19 calendar)

**Down crosses (EMA 9 below 21)** — 6 with a finished Tuesday window, 6 finished by a cross back
- Till next Tuesday: against avg +0.80%, median +0.51%, worst +2.04%; Tuesday close avg -0.25%; came back to entry 6 of 6
- Till cross back: against avg +1.47%, worst +3.19%; best in favour avg -4.50%; at cross back avg -0.49% (in its favour 2 of 6); held avg 21.5 trading days (33 calendar)

