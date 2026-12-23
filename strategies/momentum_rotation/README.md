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

## Low-loss variants (`steady.py`, results in `steady_results.md`)

Goal from the owner: at least 10% a year, high reliability, small losses. Half the money
in the momentum rotation and half in a liquid fund (6%), rebalanced monthly:

| 2015–2026 | Return per year | Worst fall | Worst year | Years up | 12-month periods that lost |
|---|---|---|---|---|---|
| 50% rotation (200 liquid stocks) + 50% liquid fund | 13.1% | −10.7% | −0.6% | 11/12 | 5% |
| 50% rotation (100 largest) + 50% liquid fund | 8.5% | −9.1% | −3.3% | 9/12 | 17% |

The truth is probably between the two rows (the first is lifted by survivorship bias):
**about 10% a year, worst fall about −10%**. Ranking by "steady risers" (return per unit
of swing) changed little. A liquid fund alone gives about 6–7% with almost no loss;
each step above that costs some risk.

## Trade daily, weekly or monthly? (owner question, same rules, 2015–2026)

| Trade | All in stocks | Half stocks, half liquid fund |
|---|---|---|
| Monthly (chosen) | 20.0%/yr, worst fall −24% | 13.1%/yr, worst fall −10.7%, 12-month losses 5% of the time |
| Weekly | 15.7%/yr, worst fall −36% | 11.2%/yr, worst fall −16% |
| Daily | 14.8%/yr, worst fall −32% | 10.8%/yr, worst fall −14.5%, 12-month losses 24% of the time |

Trading more often whipsaws in and out (the 200-day switch flips back and forth) and pays
more costs. So Koshava checks every day after 15:00, but the list is acted on once a month.
