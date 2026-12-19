# Both strategies on real option prices: can they make 20% a year on ₹50 L?

`replay.py` replays the 9-21 EMA Cross Spread and the MACD Flip Spread in 2026 with real NSE
option prices (bhavcopy), engine fills and all charges, for strike distances 1% to 3%,
nearest expiry vs 6+ days, and hold-to-expiry vs a rules exit (stop 3× credit, take 65%,
close the day before expiry). Output: [results_2026.md](results_2026.md). Rupees per lot.

## What 2026 showed (one year, 19 signals, chosen after looking: weak evidence)

| Version | Trades | Won | ₹ per lot for the year | Worst trade | Max loss per lot at entry |
|---|---|---|---|---|---|
| Both, 1% away, nearest expiry, hold | 19 | 18 | **+24,038** | −1,054 | about 11,600 |
| Both, 2% away, nearest expiry, hold | 19 | 18 | +9,412 | −35 | about 12,500 |
| Both, 2% away, 6+ days, rules exit (AGENTS.md-style) | 19 | 15 | −4,921 | −6,236 | about 11,900 |

- Every **nearest-expiry** version made money; every **6+ day** version lost. The signals'
  edge lasts a few days.
- Credits are thin at 2%+ in a low-VIX year (about 9 to 13 points for 200 points of risk).

## Longer view (2016–2026, index closes, 2026's average credits assumed)

| Side | Distance | Trades | Won | ₹ per lot per year | Losing years |
|---|---|---|---|---|---|
| Puts (EMA up + MACD green) | 1% | 154 | 138 | about +6,800 | 1 of 11 |
| Puts | 2% | 154 | 147 | about +1,700 | 4 of 11 |
| Calls (EMA down) | 1% | 51 | 40 | about −2,800 | 5 of 11 |

Credits differ by year (higher in high-VIX years), so this is a rough guide only.

## What it means

- ₹10 L a year (20%) from these signals alone needs about 40 lots in a year like 2026, or
  about 150 lots at the long-run rate. That is ₹5 L to ₹17 L of maximum loss on each trade.
- The GOAL.md limits (₹50 K a week, ₹2.5 L a year) allow about 4 lots, which is about 0.5% to
  2% a year from these signals.
- The versions that made money (nearest expiry, 1% away, short delta about 0.2 to 0.3) break
  AGENTS.md §1 as written today.
- Call spreads on down signals lost money; trade the put side only.
