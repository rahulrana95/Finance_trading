# T4.30 One-stock pattern search (ICICI Bank first)

`python3 search.py ICICIBANK` (any Nifty 500 symbol works) tests 25 patterns × 3 market
filters × 11 exits (759 combinations with enough trades). Patterns: 9 EMA crosses and
dips, 20/55-day and 52-week breakouts, candles (hammer, engulfing, doji, marubozu, three
white soldiers, inside bar, gaps), RSI, MACD, Bollinger bands, a supertrend-style flip.
Signal at the close, buy at the next open, 0.25% costs. Patterns are picked on 2015–2021
and checked on 2022–2026. "Buy any day" is the base rate each pattern must beat.
Results: `ICICIBANK_results.md` (summary) and `ICICIBANK_all.csv` (every combination).

## Answer: no pattern gives 90–100% correct on ICICI Bank in a way that makes money

- **Every 90%+ result uses a small target (0.5 ATR, about +0.8%) with a wide stop (3 ATR,
  about −4.8%).** With that exit, buying ICICI on *any random day* already wins 87%
  (2022–26), and loses money on average (−0.1% a trade) because one stop wipes out
  six wins. The "100%" rules (RSI 14 below 30, hammer above Nifty's 200-day) had 10–17
  test trades: 0.87^17 ≈ 9% chance by luck, and with 759 combinations tried, several
  such streaks are expected.
- **9 EMA rules have no edge.** Close crossing above the 9 EMA: up 20 days later
  52% of the time in test, against 55% for any day. 9 crossing above 21: 54.5% vs 54.7%.
- **Predicting the direction** (up or down N days later): the best rules were right
  55–64% of the time in test, against a base rate of 48–55%. The best, "touch the lower
  Bollinger band while Nifty is above its 200-day average", was right 72% in training
  but 57% in test (+0.6% a trade); the edge shrank by most of its size.
- What edge there is comes from **buying weakness while the market is in an uptrend**
  (lower Bollinger band, RSI 2 below 10, 3 down closes): the same finding as the
  Nifty 500 study (T4.29), small and noisy.

A 90–100% accurate backtest over 10 years almost always means the exit hides big losses,
the test saw the answer (look-ahead or tuning on the test years), or too few trades.
Past results are not a guarantee.

## Yearly return of whole strategies (`cagr.py`, results in `ICICIBANK_cagr.md`)

2015–2026, after costs, standard settings (not tuned): **buy and hold made 15.7% a year**
(worst fall −51%, 10 of 12 years up). No timing rule beat it. The best mix, "hold while
above the 200-day average, plus buy lower-Bollinger dips", made 12.9% with a −31% worst
fall. 9 EMA over 21 EMA made 1.5%. Short selling (sell first, buy back) lost 10–16% a
year, because ICICI mostly rose. No rule won every year.
