# Can we predict a Nifty 50 index breakout or support break? (T4.36)

`python3 fetch.py` downloads Nifty (from 2007) and India VIX (from 2008) into `data/`.
`python3 study.py` (about 2 s) writes `results.md`.

## Method

- **Events:**
  - Breakout: a close above the 20-day or 50-day high.
  - Support break: a close below the 20-day or 50-day low.
  - Either way, only the first one in 10 days counts.
- **Questions asked after each break:**
  - Did it **hold**: no close back through the level in 10 days?
  - Did it **follow through**: 2 ATR in the break's direction before 1 ATR against? Random ≈ 33%.
  - Was the index **further in that direction 20 days later**?
- **Conditions tested:**
  - Trend: vs the 200-day average, 50-day change.
  - VIX: level and 5-day change.
  - Volatility squeeze, RSI(14), close position in the day's range.
  - Base: how long since the level was set, how many tests of the level.
  - Breadth: from 2013 only.
- **Fair check:** cut points set on 2008–2016, checked on 2017–2026.

## Answer: no reliable way

| | 20-day breakout | 20-day support break | 50-day breakout | 50-day support break |
|---|---|---|---|---|
| Events, 2008–16 / 2017–26 | 48 / 60 | 40 / 43 | 35 / 50 | 24 / 20 |
| Held 10 days | 50% / 35% | 25% / 23% | 40% / 34% | 12% / 30% |
| Follow-through (random day ≈ 33–36%) | 33% / 40% | 42% / 28% | 31% / 34% | 12% / 35% |
| Right 20 days later (random day: up 55–63%, down 37–45%) | 60% / 65% | 40% / 30% | 71% / 66% | 42% / 35% |

- **Most breaks fail.** Breakouts fall back under the level within 10 days 50–66% of the time.
  Support breaks climb back above it 70–88% of the time.
- **Follow-through is no better than a random day.** After a support break, Nifty was higher
  20 days later 58–70% of the time. Breaking support was not a reliable sell signal in
  2008–2026.
- **No condition reliably improves the odds.** 21 of about 216 tests "held" in both periods,
  but luck alone would give about 25 with only 12–30 events per bucket. Even those reached only
  40–50% in 2017–26.
- **You can predict that a break will happen, not that it will work.** Near the 20-day high
  (within 1.5%), Nifty breaks it within 10 days 65–71% of the time, or 74–78% when RSI(14) is
  at least 65. Near the 20-day low, it breaks 54–62% of the time, or about 69% when Nifty is
  below its 200-day average. But most of those breaks reverse, so knowing in advance doesn't
  make money.
- **What fits these numbers better:** fading breaks rather than chasing them, for example
  defined-risk option spreads beyond the level. That still needs its own test, and it loses in
  real trend moves like 2008 and March 2020.

There are few events (20–60 per period), so every percentage here has an error of roughly
±7–10 points. Not a guarantee.

# Follow-up: sell a hedged put after a break? (T4.37)

Scripts:
- `spreads.py`: needs `uv run --project backend`, takes about 70 s, writes `spreads_results.md`.
- `falls.py`: writes `falls_results.md`.
- `early.py`: writes `early_results.txt`.

The test sold credit spreads on real NSE closing prices (2019–2026) with all costs:
- **Short strike:** the one nearest delta 0.12, 0.08 or 0.05, never above.
- **Hedge:** 200 points further out.
- **Exit:** at the close the day before expiry.
- **Signals:** after each 20-day breakout and each 20-day support break, compared with the same
  spread opened on every day.

Expiry choices:
- **Next week (6+ days):** the only one AGENTS.md allows.
- **2 weeks and 3 weeks:** research only; the rules don't allow them.

## Results, per lot (65 units)

| Trade | 2019–22 | 2023–26 |
|---|---|---|
| Put spread, any day (baseline), next week, 0.12 delta | 86% won, +₹13 avg, worst −₹15,543 | 81% won, −₹141 avg, worst −₹13,238 |
| Put spread after a breakout, next week, 0.12 | 87% won, +₹224 avg | 86% won, −₹91 avg, worst −₹5,976 |
| **Put spread after a support break, next week, 0.12** | **13 of 13 won, +₹482 avg** | **14 of 14 won, +₹469 avg** |
| Put spread after a support break, next week, 0.08 | 83% won, +₹220 avg | 13 of 13 won, +₹228 avg |
| Call spread after a support break (follow the break) | loses in every version | loses in every version |
| 2- and 3-week expiries | mixed; 3 weeks lost after support breaks in 2023–26 | |

- **Selling a hedged far-out put on a random day roughly breaks even after costs.** About 85%
  of trades win, but one bad week costs about ₹13–17k per lot, which wipes out about 25 wins.
- **Breakouts add nothing** over a random day.
- **Support breaks:** the only combination that made money in both halves is a bull put spread
  sold the day Nifty closes below its 20-day low, next-week expiry, short strike at delta 0.12.
  It won all 27 trades in 2019–2026, averaging +₹470 per lot.
  - That is about 3.8% of the ₹12k risked per trade.
  - The short strike was 1.6–6.3% below Nifty (it's further away when VIX is high).
  - It fits AGENTS.md: delta ≤ 0.12, hedged, next-week expiry, closed the day before expiry.
- **Longer expiries are not safer.** In the worst 1% of cases after a support break, Nifty fell
  6.6% within 1 week, 15% within 2 weeks and 30% within 3 weeks (2008, 2020). Next week is the
  safest choice.

## Is it safe? Not proven

- **Few trades:** 27 is a small sample. With zero losses in 27, the true loss rate could still be
  up to about 11% (95% bound).
- **Losses before 2019:** on 2008–2018, using VIX to estimate the strike, 4 of 51 support breaks
  closed below the short strike by the exit day (2009, 2014, and twice in 2015). Each would have
  lost about ₹0–6.5k per lot. Across 2008–2026 that's 4 of 84 (about 5%). The estimate stays
  positive, but thin: about +₹170 per trade.
- **Few trades a year:** only 3–4. Per lot that's about +₹1,600 a year in a good stretch.
- **Crash luck:** the 28 Feb 2020 trade was entered just before the crash and survived because
  it expired before the big fall. After that the 10-day gap rule blocked new entries while
  Nifty kept breaking lower every day.

**Verdict:** this is a paper-trade candidate, not a proven edge. It must run on paper for 8
weeks first (AGENTS.md §3). Past results; not a guarantee.
