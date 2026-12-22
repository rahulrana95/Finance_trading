# Nifty 100 stocks: stability and simple long-only strategies

Research for the Steady v2 stock paper app (AGENTS.md §10: NSE cash, delivery only, no
shorting). Nothing here sends orders.

## Run

```
python3 n100_dl.py DATA_DIR                       # Yahoo adjusted closes (dividends + splits) for DATA_DIR/n100.csv
python3 fo_universe.py BHAV_ROOT DATA_DIR/fo_month.csv   # monthly stock-futures turnover from NSE bhavcopies
python3 fut_px.py BHAV_ROOT DATA_DIR/px SYM,...    # prices from futures for merged / delisted names (DHFL, RELCAPITAL, HDFC ...)
uv run --project backend python n100_study.py DATA_DIR   # stability 2016-2026 + strategies on TODAY's list
uv run --project backend python n100_pit.py DATA_DIR     # strategies on a point-in-time list, 2019-2026 (the honest one)
```

`map.csv` maps old NSE symbols to today's (e.g. ZOMATO -> ETERNAL, TATAMOTORS -> TMPV).

## Results (2026-12-21)

**Stability** (`stability.csv`, `results_today_list.txt`): 77 of today's Nifty 100 have
2016–2026 prices. Score = average rank of volatility, max drawdown, losing years and worst
year. Steadiest: Pidilite (0 losing years of 11, worst year +3%), HDFC Bank, Nestle,
Power Grid, UltraTech, Torrent Pharma, Bajaj Auto, L&T, Kotak, NTPC, Titan, ICICI Bank.
This describes the past only; it is chosen with hindsight.

**Strategies, honest version** (`results_point_in_time.txt`): each month the universe is
the 100 most traded F&O stocks over the past 3 months (known at that date), so stocks that
later collapsed (DHFL, Reliance Capital, Yes Bank) are included. Monthly rebalance, 0.2%
cost per side, cash earns 6%, before tax. 2019 is Feb–Dec.

| Strategy | CAGR 2019–26 | Max drawdown | Losing years (of 8) |
|---|---|---|---|
| Nifty 50 buy and hold | 11.7% | −38% | 1 |
| Equal weight, all 100 | 16.4% | −44% | 0 |
| Low volatility 20 | 14.2% | −28% | 1 |
| Momentum 10 (12-1 month) | 22.7% | −43% | 1 |
| Momentum 20 | 17.3% | −42% | 2 |
| Momentum 20 + Nifty above 200-day avg | 19.2% | −19% | 1 (−1%) |
| Low volatility 20 + Nifty above 200-day avg | 10.6% | −14% | 0 |
| Walk-forward (pick best so far each January) | 17.9% (2021–26) | | 1 |

The same strategies on today's list (survivors only) show 4–8% more a year: that gap is
survivorship bias, and why the point-in-time numbers are the ones to use.
No strategy had high returns and zero losing years. Small Momentum 20 + market filter
loss years (−1% in 2019) and a −19% drawdown are the best balance found.
