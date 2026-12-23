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
