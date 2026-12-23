# Nifty 50 breakout study (T4.35)

Question: which patterns predict a breakout that works, in today's Nifty 50 stocks?

`python3 study.py` (about 2 s) writes `results.md`. `python3 sensitivity.py` re-runs it for other
breakout and holding lengths. Prices come from `data/stocks/ohlc` (fetch with
`strategies/pattern_study/download.py`).

## Method

- **Breakout:** a close above the highest high of the last 50 days, and the first one in 10 days.
- **Trade:** buy at the next day's open and follow it for 20 days, with 0.45% round-trip costs.
- **Follow-through:** price reaches +2 ATR before it falls −1 ATR. A random entry gets this
  about 33% of the time.
- **Conditions tested (17):** these are measured at the breakout close:
  - quiet before the move (ATR squeeze), base depth and length, tests of the level
  - breakout-day volume, volume drying up before, close near the day's high, gap up
  - size of the breakout, RSI, 20-day run-up, distance above the 200-day average
  - strength vs Nifty, also a 52-week high, NR7 the day before, higher lows
  - Nifty above its 200-day average
- **Testing:** cut points were set on 2015–2020 and checked on 2021–2026. t-stats are clustered
  by month.

## Answer

**Breakouts do not predict well in Nifty 50 stocks.**

- **All breakouts:** follow-through was 31–32%, compared with 34–35% for random days in the same
  stocks. The excess return over Nifty was +0.2%, compared with +0.6% for random days.
- **Other definitions:** in all 24 combinations (20/50/100/250-day highs, held 10/20/60 days,
  both periods), breakouts did worse than random days.
- **No single condition held** in both periods. These are the folk rules that failed:
  - high volume: helped in 2015–20, not after
  - a tight squeeze before the move
  - a long, flat base
  - many tests of the level
  - closing at the day's high: worse, t = −2.1
  - a 52-week high: worse in 2021–26
- **The one condition that held** is a warning, not an edge: breakouts while Nifty is below its
  200-day average lost about 1.4% against Nifty in both periods (t = −3.0 in 2021–26).
  Don't trust breakouts in a falling market.
- **Predicting a breakout before it happens (Part B):** a stock within 3% of its 50-day high
  breaks out within 10 days about 55% of the time. Strong stocks (well above the 200-day
  average, beating Nifty) do it about 58–59% of the time, a small lift. Since the breakouts
  themselves don't pay, predicting them doesn't help either.
- **The Nifty index itself:** 57 breakouts since 2015, 37% follow-through and +0.8% over 20
  days. That is too few to call it an edge.

## What has worked better in this repo

- Buying pullbacks in an uptrend: RSI(2) < 10 above the 200-day average
  (`strategies/pattern_study`).
- Monthly momentum rotation (`strategies/stocks_momentum_rotation_momentum_rider`): +13.9% a
  year in its backtest, worst fall −10%.

The study uses today's Nifty 50, so stocks that left the index are missing and results look
better than reality. Not a guarantee.
