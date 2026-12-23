# T4.29 Pattern study: which setups work, on which stocks, and how stocks move together

`download.py` fetches adjusted daily prices for the Nifty 500 (2013 to today) into
`data/stocks/ohlc/` (git-ignored). `study.py` runs everything in about 20 seconds and
writes `results_raw.md`, `sector_scores.csv` and `sector_correlation.csv`.

Method: signal at day t's close, buy at the next open (no look-ahead). Each trade has a
stop at 1.5 ATR and a target at 3 ATR, held at most 10 trading days; costs 0.25% a round
trip. Train 2013–2020, test 2021–2026. A random-day trade is the baseline every pattern
must beat. t-statistics use monthly averages, because signals on the same day are not
independent. Survivorship bias: these are today's Nifty 500 members, so stocks that fell
out are missing and every long result looks better than it was. Past results are not a
guarantee.

## 1. Patterns (10-day trade, net of costs)

| Pattern | Train avg / win % | Test avg / win % | Verdict |
|---|---|---|---|
| Random day (baseline) | +0.18% / 43.6% | +0.12% / 43.6% | the bar to beat |
| RSI(2) < 10 while above the 200-day average | **+0.47% / 47.1%** (t 3.3) | **+0.45% / 46.6%** (t 3.1) | only clear winner, in both halves |
| 3 down days while above the 200-day average | +0.41% / 46.1% (t 2.4) | +0.40% / 46.0% (t 2.2) | same idea (buy the dip in an uptrend) |
| Pullback to the 20-day EMA in an uptrend | +0.28% | +0.30% | small edge, weak t |
| 20-day breakout on 1.5× volume | **−0.25%** | **−0.09%** | loses as a short trade; whipsaws through tight stops |
| New 52-week high | +0.32% | +0.22% | no better than random as a 10-day trade |
| Support bounce (near the 60-day low) | −0.08% | +0.07% | no edge |
| Squeeze breakout, NR7, MACD, golden cross, EMA cross, gap-up | mixed | mixed | none beat random in both halves |
| Support break (as a "sell/avoid" signal) | −0.22% | **+0.43%** | not a reliable exit: since 2021 breaks of support bounced more often than not |

Breakouts do better held longer: 60 days after a breakout, stocks beat Nifty by
4.3% (train) and 5.1% (test), against 2.6% and 3.8% for a random day. So a breakout is
a medium-term momentum signal, not a short-term trade with a tight stop.

Year by year the buy-the-dip winner (RSI 2) lost in 2018, 2019, 2022, 2025 and 2026: it
is a small, noisy edge (about +0.45% a trade), not a reliable money machine.

## 2. "Which pattern does each stock follow?" (the key test)

For 2,608 stock + pattern pairs with enough trades, the training-period result had almost
no link to the test-period result (rank correlation **0.04**). Picking each stock's best
pattern in training gave +1.69% a trade in training but **+0.21%** in test, the same as
using that pattern on every stock (+0.23%). So "this stock reliably follows this pattern"
is noise in this data; the pairs that looked good in both halves (in `results_raw.md`)
are what chance alone would produce among 2,600 tries.

## 3. Top stocks per sector

Scored within each sector on the last 3 years: Sharpe ratio, share of rolling 12-month
periods that were positive, and the smallest drawdown. The full list is in
`sector_scores.csv`; the top 3 per sector are in `results_raw.md`.

Walk-forward test: each January, buy the top stock in each of the 20 sectors (scored on
the prior 3 years) and hold for the year, 2017–2026. Result: **22.3% a year, against
25.3% for all stocks equally weighted and 11.8% for Nifty**; leaders beat the
equal-weight average in only 4 of 10 years. Being a sector leader did not predict the
next year.

## 4. Correlation (last 2 years of daily returns)

- Average pair of stocks: 0.24. Same sector: 0.31. Different sectors: 0.24. Sector
  membership adds little: most of the co-movement is the whole market.
- Sector averages move together strongly (0.6–0.87): Capital Goods, Construction,
  Financials, Auto and Power are the most tied together; IT, Textiles and Media are the
  least tied to the rest.
- The 20 sector leaders have low pairwise correlation (mostly 0.05–0.4), so a basket of
  them is well spread. REITs (Embassy, beta 0.15) and Marico (0.56) move least with
  Nifty; Amber (1.37) and Nava (1.26) the most.

## What this means for the signal engine (T4.28)

- The short-horizon breakout rule in `steady.signals` is the kind of setup that lost
  here as a 10-day trade with a tight stop. A buy-the-dip-in-an-uptrend rule (RSI 2 below
  10 above the 200-day average) is the better short-term candidate, with a small edge.
- Breakouts and 52-week highs belong on the medium horizon (hold 1–3 months).
- Per-stock pattern matching should not be built: it did not hold out of sample.
- Any change goes paper first for 8 weeks (AGENTS.md section 3).
