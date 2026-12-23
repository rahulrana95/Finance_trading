# Large caps: which rule combinations work on the most reliable stocks? (research, T4.27)

Large caps = Nifty 100 (SEBI: top 100 by market value). Universe: today's Nifty 100 plus
seven former large caps that fell out (Yes Bank, Vodafone Idea, Zee, Bandhan Bank, Biocon,
Aurobindo, IGL). Yahoo adjusted closes 2013–2026 (`data/stocks/`, git-ignored).

"Reliable 20" are re-chosen **each January from the 5 years before it only** (volatility,
max drawdown, losing years, worst year). 352 combinations: universe (reliable 20 / all) x
stock pick (all, 12- or 6-month momentum, low volatility, near 52-week high, RSI dip; top 5
or 10) x stock trend filter (none, above 100/200-day average, EMA 50 > 200) x market filter
(none, Nifty above 200-day average) x monthly / quarterly rebalance. Costs 0.2% per side,
cash 6%, before tax. Long only, delivery (AGENTS.md section 10). Nothing here sends orders.

Run: `cd backend && uv run python ../strategies/large_cap_combos/study.py` (after
`python3 ../strategies/stocks_nifty100/n100_dl.py ../data/stocks`).

## Results, 2021–2026 (Nifty 50: +10.8% a year, max drawdown −17%)

| Rule on the reliable 20 | CAGR | Max drawdown | Losing years (of 6) |
|---|---|---|---|
| Hold all 20 equally | 15.2% | −23% | 1 (−4%) |
| Top 5 by 6-month momentum, stock above 100-day avg, Nifty above 200-day avg, monthly | **22.4%** | **−14%** | 0 (worst +2%) |
| Top 5 by 12-month momentum, Nifty above 200-day avg, monthly | 22.4% | −18% | 1 (−5%) |
| Top 10 by 12-month momentum, Nifty filter | about 18% | | 1 (−7%) |
| Low volatility 10 | about 13% | | 1 (−4%) |

- Momentum top 5 on the reliable 20 is a **family**, not one lucky setting: almost every
  6-month-momentum top-5 variant made 21–22% a year with drawdowns of 14–19%.
- But in 2018–2020 the same rules made only 1–22% a year, so it is not steady across periods,
  and it was picked from 176 tries with hindsight.
- **Walk-forward (the honest test)**: a rule fixed in advance (best return per unit of
  drawdown, drawdown under 25%) picked an RSI-dip rule every year and made **+6.4% a year**
  (max drawdown −3%), below Nifty. The selection rule was too cautious; changing it now
  would be tuning on the answer.
- **"All large caps" numbers (+24–45% a year) are inflated**: today's Nifty 100 includes
  stocks that became large because they rose (BSE, HAL, Mazagon Dock, Trent). The earlier
  point-in-time study (`../stocks_nifty100/`) found momentum on real large caps of the time
  at 17–23%.
- Survivorship affects the reliable 20 too (they are drawn from today's list plus seven
  dropouts), so real results would likely be somewhat lower.

Full tables: `results.md`, `combos_2021_2026.csv`.
