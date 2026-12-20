# Index search: simple signal combos on five indices

Research only. Nothing here sends orders. AGENTS.md §1 still allows **Nifty 50 options only**;
the other indices are tested to see whether the Nifty result holds up elsewhere.

## Run

```
uv run --project backend python strategies/index_search/bse.py RAW_DIR CACHE_DIR      # Sensex from BSE (2024+)
EXTRACT_SYMBOLS=FINNIFTY,MIDCPNIFTY uv run --project backend python strategies/multi_underlying/extract.py BHAV_ROOT CACHE_DIR YEAR
uv run --project backend python strategies/index_search/search.py CACHE_DIR [CACHE_DIR ...] --check   # must print the Trend Rider numbers
uv run --project backend python strategies/index_search/search.py CACHE_DIR [CACHE_DIR ...]
```

Output: `results.txt` (console) and `results.csv` (all 252 combos x 5 indices).

## What is tested

7 signals (EMA 9/21 cross, MACD histogram flip, RSI 14 crossing 50, close crossing SMA 50,
20-day breakout, EMA or MACD, EMA or MACD or RSI) x 3 sides (up = put spreads, down = call
spreads, both) x 3 filters (none, 20-day return, SMA 50) x 4 distances (0.5, 1, 1.5, 2%) = 252
combos. The trade is always nearest expiry, hedge 0.85% further out (200 points on Nifty),
held to expiry, one at a time, real option closes with costs, notional = 7,500 Nifty units,
returns on Rs 50 L.

Data: Nifty and Bank Nifty 2019–2026, Fin Nifty 2021–2026, Midcap Select 2023–2026 (NSE
bhavcopies), Sensex 2024–2026 (BSE publishes its F&O bhavcopy only from Jan 2024).

## Result (2026-12-20)

| Index | Combos with no losing year | Best of them (avg a year) | Trend Rider combo there | Walk-forward |
|---|---|---|---|---|
| Nifty (8 yrs) | 15 | EMA/MACD/RSI both ways, 1%: +25.3% (worst trade −₹13.0 L) | **+22.7%, 0 losing years** | **+8.3%** (6 yrs) |
| Bank Nifty (8 yrs) | 1 | RSI up + SMA50, 1.5%: +13.7% | −8.4% | −0.6% |
| Fin Nifty (6 yrs) | 4 | MACD down (calls), 2%: +10.0% | −10.9% | −33.5% |
| Midcap Select (4 yrs) | 14 | EMA/MACD/RSI down + SMA50, 0.5%: +21.2% | −33.2% | −0.8% (2 yrs) |
| Sensex (3 yrs) | 43 | EMA/MACD/RSI both ways, 1.5%: +40.2% | +2.6% | +2.8% (1 yr) |

- No combo has zero losing years on more than 2 of the 5 indices. Only 4 of 252 are
  profitable on average on all five.
- The winners change from index to index (puts on Nifty, calls on Fin Nifty and Midcap,
  both ways on Sensex). With 252 tries, short histories and few trades, that is what chance
  looks like. It is not a pattern to trade.
- The only number that is not picked with hindsight is the walk-forward. It is positive
  only on Nifty (+8.3% a year), close to the +7.6% found earlier.
- Bank Nifty, Fin Nifty and Midcap have had monthly expiries only since Nov 2024, so their
  recent trades run longer than a week.
- Many "no losing year" rows still have a worst trade of −₹10 L to −₹16 L at this size.

Conclusion: keep Trend Rider on Nifty. Nothing here earns a place next to it.
