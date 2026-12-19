# Trend Put Spread on other underlyings (research, in progress)

The same `decide()` as [../nifty50_trend_put_spread/](../nifty50_trend_put_spread/), run on
Bank Nifty and 8 large-cap stocks with real NSE option prices for 2019–2026.

- `extract.py`: pulls the option and future bars out of the raw NSE files.
- `run.py`: runs the rules. The spread width is 0.85% of the price (200 points on Nifty),
  and every trade gets the same rupee exposure as 7,500 Nifty units.
  - Index closes come from Yahoo (`data/banknifty_daily.csv`).
  - Stock closes come from NSE's own figure (files from 2024) or put-call parity before that.
  - Stock options are physically settled, so they are valued at intrinsic on the last close before expiry.
- `run.py CACHE --check`: proves the pipeline. Nifty with 200-point spreads reproduces
  backtest.py exactly. Parity closes match Yahoo within 0.06% (median) and 0.26% (95th percentile).

## First results (on ₹50 L)

| | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | Average |
|---|---|---|---|---|---|---|---|---|---|
| Nifty (0.85% width) | +10.1 | +26.9 | +22.2 | +2.6 | +4.7 | +34.7 | +33.3 | +19.7 | +19.3% |
| Bank Nifty | −8.8 | +23.1 | +1.9 | −11.7 | −25.4 | −28.8 | −11.0 | −6.3 | −8.4% |
| Reliance | −1.9 | +17.8 | +2.9 | −26.2 | −52.0 | −74.8 | −108.8 | −65.2 | −38.5% |

Stocks only have monthly expiries, so a 1% put is held for 2–5 weeks and is breached far
more often. Bank Nifty's weekly expiry ended in November 2024. The other stocks are not
finished yet. Not a guarantee; research only. AGENTS.md §1 allows Nifty 50 options only.
