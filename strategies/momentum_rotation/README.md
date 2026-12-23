# T4.31 Momentum rotation (stocks, hold at most 6 months)

`python3 backtest.py` (about a minute). Rules are written in the file header: each month
buy the strongest of the 200 most traded Nifty 500 stocks (6-month return, skipping the
last month), at most 2 per industry, sell when a stock leaves the top 2N or after 6
months; optional: hold cash when Nifty is below its 200-day average. Next-open trades,
0.35% costs a side, cash at 6%. Standard textbook settings, not tuned. Results:
`results.md`.

| 2015–2026 | Return per year | Worst fall | Years up |
|---|---|---|---|
| Nifty 50 | 9.7% | −38% | 10/12 |
| Top 20 of 200, with market filter | 20.0% | −24% | 8/12 |
| Top 20 of 200, no filter | 26.0% | −38% | 10/12 |
| Top 10 of 100 largest, with filter | 15.0% | −26% | 8/12 |
| Top 20 of 100 largest, with filter | 10.6% | −26% | 7/12 |

Honest reading: the 200-stock results are inflated by survivorship bias (today's list
leaves out stocks that collapsed, and momentum often buys those before they fall). The
large-cap pool, where that bias is smaller, gives 10–17% a year. Expect roughly 12–18%
a year over a long run, with losing years (−8% to −12%) and falls of about 25%. It is
the most reliable long-only edge in this repo, not a guarantee. Paper first for 8 weeks
(AGENTS.md section 3), within ₹20 L paper capital, 5% per stock, 2 per industry.
