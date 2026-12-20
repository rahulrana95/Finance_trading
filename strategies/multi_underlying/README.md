# Trend Rider (Trend Put Spread) on other underlyings (research)

The same `decide()` as [../nifty50_trend_put_spread_trend_rider/](../nifty50_trend_put_spread_trend_rider/), run on
Bank Nifty and 8 large-cap stocks with real NSE option prices for 2019–2026.

- `extract.py`: pulls the option and future bars out of the raw NSE files.
- `run.py`: runs the rules. The spread width is 0.85% of the price (200 points on Nifty),
  and every trade gets the same rupee exposure as 7,500 Nifty units.
  - Index closes come from Yahoo (`data/banknifty_daily.csv`).
  - Stock closes come from NSE's own figure (files from 2024) or put-call parity before that.
  - Stock options are physically settled, so they are valued at intrinsic on the last close before expiry.
- `run.py CACHE --check`: proves the pipeline. Nifty with 200-point spreads reproduces
  backtest.py exactly. Parity closes match Yahoo within 0.06% (median) and 0.26% (95th percentile).

## Results on ₹50 L (`results.txt`)

| | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | Average | Trades / won | Worst trade |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Nifty (0.85% width) | +10.1 | +26.9 | +22.2 | +2.6 | +4.7 | +34.7 | +33.3 | +19.7 | **+19.3%** | 71 / 67 | −₹6.1 L |
| Bank Nifty | −8.8 | +23.1 | +1.9 | −11.7 | −25.4 | −28.8 | −11.0 | −6.3 | **−8.4%** | 60 / 45 | −₹14.9 L |
| Reliance | −1.9 | +17.8 | +2.9 | −26.2 | −52.0 | −74.8 | −108.8 | −65.2 | **−38.5%** | 42 / 24 | −₹23.3 L |
| HDFC Bank | +4.1 | −12.9 | +1.8 | −76.6 | −50.2 | +43.6 | +9.3 | −77.0 | **−19.7%** | 47 / 32 | −₹19.4 L |
| ICICI Bank | +19.5 | +2.1 | +22.7 | −29.8 | +4.6 | +12.5 | −38.6 | −64.7 | **−9.0%** | 49 / 37 | −₹21.9 L |
| Infosys | +12.9 | +28.8 | −25.8 | +6.6 | +3.4 | +10.8 | −42.6 | −75.1 | **−10.1%** | 51 / 38 | −₹20.4 L |
| TCS | +15.2 | +9.7 | +13.7 | −41.7 | −24.7 | −7.6 | −75.7 | −23.0 | **−16.8%** | 41 / 29 | −₹18.2 L |
| ITC | −5.3 | +11.2 | −83.5 | −20.3 | +21.4 | −31.6 | −98.5 | −14.6 | **−27.6%** | 47 / 30 | −₹19.1 L |
| HUL | +15.6 | +6.3 | +22.4 | +6.4 | −73.7 | +35.3 | −109.5 | −69.5 | **−20.8%** | 45 / 31 | −₹25.7 L |
| Bharti Airtel | −53.4 | +13.3 | +41.8 | +2.1 | +11.8 | +26.2 | +40.5 | +25.4 | **+13.5%** | 49 / 38 | −₹20.3 L |

**The setup works only on Nifty.** Bank Nifty and 8 of 9 stocks lose on average, and every
underlying other than Nifty has a worst trade of −₹15 L to −₹26 L.

- **Why stocks lose:** they only have monthly expiries, so a put sold 1% below sits open for
  2–5 weeks and is breached far more often (only 50–78% of trades won).
- **Bharti Airtel's +13.5%** is one positive result out of 9 stocks, which is likely luck.
- **Bank Nifty:** its weekly expiry ended in November 2024.
- **HUL 2025–2026** is affected by the December 2025 demerger (strike adjustments).

Research only, not a guarantee. AGENTS.md §1 allows Nifty 50 options only.
