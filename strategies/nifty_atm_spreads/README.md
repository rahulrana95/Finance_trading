# Nifty ATM credit spreads: a pattern that reliably pays? (T4.38)

**Research only.** An at-the-money short leg has delta ≈ 0.5. AGENTS.md §1 (🔒) allows at most
0.12 at entry and next-week expiry only. Nothing here may be traded or added to the app unless
the owner changes that limit in their own commit.

`uv run --project backend python strategies/nifty_atm_spreads/search.py` (about 40 s) writes
`results.md`.

## Method

- **Trades:** every day from 2019 to 2026, sell an ATM put spread (betting Nifty stays up) or
  an ATM call spread (betting it stays down), 200 points wide.
- **Expiries:** the nearest expiry, and next week's (6+ days).
- **Prices:** real NSE closing prices, all costs, held to expiry.
- **Patterns:** 18 conditions, alone and in pairs (171 per side and expiry):
  - trend: vs the 200-day average, EMA 9/21
  - momentum: RSI(2), RSI(14), up/down streaks, 1% days, 5-day move
  - VIX: high, low, rising
  - breaks: 20-day high and low
- **Fair check:** patterns ranked on 2019–22, then checked on 2023–26.

## Answer: no reliable pattern

- **Selling ATM spreads every day:**
  - Put spreads made a little in 2019–22 (+₹94 to +₹220 per lot per trade), then lost in
    2023–26 (−₹701 to −₹1,110).
  - Call spreads lost in both periods.
  - Wins are 55–67%, but a loss costs about ₹9–10k against a typical win of about ₹4k.
- **The best patterns failed when checked.** The top 10 put-spread patterns from 2019–22 won
  74–82% of the time and made +₹1,000–2,000 a trade. In 2023–26 only 2 of 10 (nearest expiry)
  and 0 of 10 (next week) still made money. That's no better than patterns picked at random,
  so the ranking found luck.
- **The only consistent sign is weak:** selling an ATM call spread when VIX < 13.
  - 2019–22: few trades (51), +₹24 to +₹462 average.
  - 2023–26: 59–63% won, +₹181 to +₹201 average, worst −₹9–10k.
  - The trades overlap day to day, so the real sample is much smaller than 400.
  - It isn't allowed by the rules anyway.

Past results; not a guarantee.
