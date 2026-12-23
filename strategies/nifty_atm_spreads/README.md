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

# Follow-up: 4-week (monthly) expiry with trend signals (T4.39)

**Research only:** the rules allow next-week expiry only. `month.py` (about 40 s) writes
`month_results.md`.

**Method:**
- **Trade:** sell a put spread on bull signals or a call spread on bear signals, with the first
  expiry at least 25 days away.
- **Strikes:** ATM, or the strike nearest delta 0.12. The hedge is 200 points further out.
- **Prices:** real NSE prices, all costs, held to expiry.
- **Signals:** EMA 9 vs 21, price vs SMA 20 and SMA 200, SMA 20 vs SMA 200, MACD vs its signal
  line, MACD vs 0. Tested alone and in pairs and threes (41 combos per side).
- **Counting:** one trade per expiry, so overlapping 4-week trades aren't counted many times.

## Answer: nothing sustains, and almost everything loses

| Sell, 4 weeks | No signal, 2019–22 → 2023–26 | Best combo from 2019–22, in 2023–26 |
|---|---|---|
| ATM put spread | −₹1,048 → −₹2,154 a trade | MACD > signal: 49% won, −₹2,216 |
| ATM call spread | −₹3,211 → −₹2,004 | Close < SMA 20 + MACD < signal: 42% won, −₹1,463 |
| 0.12-delta put spread (5% away) | −₹61 → −₹401 | Close > SMA 20: 80% won, −₹343, worst −₹14,264 |
| 0.12-delta call spread | −₹741 → −₹965 | Close < SMA 20 + MACD < 0: 78% won, −₹458 |

- **Not one combo made money in 2023–26** for ATM spreads or 0.12-delta put spreads. For
  0.12-delta call spreads, 12% did, which is luck.
- **ATM:** in 4 weeks Nifty has time to move against you. A typical win of about ₹3,000 doesn't
  cover a loss of up to about ₹10,000.
- **0.12 delta:** the short strike is 5% away and wins about 80% of the time. But the credit is
  only about 10 points (about ₹650 per lot) before costs, and one bad month (up to −₹14–28k)
  wipes out the gains.
- **Compare:** the next-week 0.12-delta put spread sold on a support break
  (`nifty_index_breaks`) is still the only version that made money in both halves.

There are only 12–45 trades per combo, so every win rate has about ±10–15 points of error.
Past results; not a guarantee.
