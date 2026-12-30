# Nifty 30-minute MACD: does price stay on the signal's side? (T4.41)

`uv run --with pyarrow --with pandas python strategies/intraday_macd30/study.py` writes
`results.md`.

**Research only.** Selling ATM options is above the 0.12 delta limit in AGENTS.md, and intraday
trading is not in the rules.

## The owner's test

- **Entry:** when the 30-minute MACD(12,26,9) histogram turns green, sell an ATM put. When it
  turns red, sell an ATM call.
- **Exit:** when the histogram peaks, meaning the first bar where it shrinks.
- **Scoring:** WIN if Nifty is no more than 20 points against the bet at the exit.
- **Also tested:**
  - holding until the colour changes
  - the MACD line crossing zero
- **Baseline:** every 30-minute bar, held for the same number of bars.

## Data

- **1-minute Nifty → 30-minute bars:** 2021-05 to 2026-07-02.
- **Yahoo 30-minute bars:** 2026-10-01 to 2026-12-30.
- **Missing:** July to September 2026.

## Answer: the signal does worse than random timing

| Signal, hold until it peaks | 2026: WIN % (random) | 2021–2025: WIN % (random) |
|---|---|---|
| Histogram turns green → sell put | 56% (61%) | 59% (67%) |
| Histogram turns red → sell call | 49% (60%) | 51% (63%) |
| MACD crosses above 0 → sell put | 49% (60%) | 60% (64%) |
| MACD crosses below 0 → sell call | 47% (55%) | 48% (59%) |

- **Every version, in both periods, wins less often than picking a random bar.** By the time
  the histogram flips on a 30-minute chart, part of the move is over, and Nifty often pulls
  back a little. That hurts sellers.
- **Holding longer is worse.** Holding until the colour changes or until the zero line is
  crossed back drops 2026 wins to 24–53%.
- **Nifty went more than 20 points against the bet during the hold 65–95% of the time.** A
  20-point band is smaller than normal 30-minute noise.
- **Trend-following shape:** the average move is often positive but the median is negative.
  A few big moves pay for many small losses. That favours buying a breakout and riding it, not
  selling options and hoping price stays put. The intraday search (`../intraday_search`)
  already found no reliable intraday buying edge after costs either.
- **Why it looks good on the chart:** you see each peak only after it has happened. At the
  moment of the flip, you don't know whether it's a big move or a quick reversal.

These are index points only, not option profit or costs. Not a guarantee.

## Search for a winning 30-minute rule (T4.42)

`search.py` writes `search_results.md`; `rsi_check.py` writes `rsi_check.md`.

- **What was searched:**
  - 36 conditions known at a bar's close, alone and in pairs
  - bet up or down
  - hold 1, 2, 4 or 8 bars, or to the close
  - 3,220 rules in total
- **How rules were picked:** on 2021-05 to 2023.
- **How they were checked:** on 2024 to 2026-07, and on fresh Yahoo bars from Oct to Dec 2026.
- **Baseline:** random bars at the same time of day with the same hold.
- **Seller score** (ends no more than 20 points against the bet):
  - 11 of the top 15 beat random in the test years; across all rules the figure is 44%.
  - Only 4 of 15 beat random in Oct to Dec 2026.
  - Most top picks need a weekday filter, which is probably luck.
- **Buyer score** (average points): 3 of the top 15 held in the test years; about half of all rules do. Nothing found.
- **The one theme that held, without a weekday filter:** 30-minute RSI(14) above 70 → Nifty keeps
  going up for the next 1 to 4 bars.

  | Period | WIN %, 4 bars | Random |
  |---|---|---|
  | 2021–23 | 78% | 70% |
  | 2024–26 | 70% | 66% |
  | Oct–Dec 2026 | 74% | 63% |

  - The average gain in 2024–26 was only about +1.4 points in 2 hours, too small to pay option
    costs.
  - The mirror rule (RSI below 30 → down) did worse than random.
  - Nifty's upward drift probably explains most of this.
- **Verdict:** no winning formula. RSI above 70 is a weak lead. It would need testing with real
  option prices and costs, then 8 weeks of paper trading.

## RSI above 70 with real option prices and costs (T4.43)

`uv run --project backend python strategies/intraday_macd30/options_check.py` writes
`options_results.md`.

- **Data:** 1-minute nearest-weekly Nifty option prices from `data/intraday/cube.npz`,
  2021-05 to 2026-07.
- **Entry:** at the next minute after the 30-minute bar closes, with RSI(14) above 70.
- **Exit:** after 1, 2 or 4 bars, or at 15:15.
- **Fills and costs:** slippage of max(0.1 point, 0.5%) per leg per side, plus all charges, for
  65 units.
- **Baseline:** the same trade at every 30-minute bar.

| 2024–2026-07, hold 4 bars (2 hours) | Signal avg ₹/trade | Every bar avg ₹ | Win % | Worst ₹ |
|---|---|---|---|---|
| Bull put spread, ATM / −200 | −167 | −218 | 44% | −11,346 |
| OTM bull put spread, −100 / −300 | −120 | −159 | 47% | −7,291 |
| Buy ATM call | −201 | −224 | 39% | −10,564 |
| Sell ATM put, naked (never allowed) | +55 | −79 | 58% | −12,706 |

- **Losses:** every defined-risk version loses money in 2024–26 at every hold.
  - The signal loses less than random bars, so RSI does carry a small amount of information.
  - But slippage and charges, about ₹150–250 per round trip, cost more than the edge earns.
- **Only two versions made money:**
  - **Naked ATM put:** about +₹55 a trade against a worst case of −₹12,700. Naked selling is
    banned anyway.
  - **Expiry day:** the ATM/−200 spread made +₹120 a trade, with mixed years (+16K, −4K, −6K,
    +11K, +18K and +2K for 2021 to 2026). Trading on expiry day and in the nearest expiry is
    banned by AGENTS.md.
- **Overlap:** signals on back-to-back bars overlap, so the trades aren't independent. The real
  evidence is weaker than the counts suggest.
- **Verdict:** RSI above 70 is not a tradable formula under the current rules. Research only;
  not a guarantee.

## MACD flips sold with a hedge: when to enter, when not (T4.44)

`uv run --project backend python strategies/intraday_macd30/macd_filters.py` writes
`macd_filters_results.md`.

**Setup**
- **Trades:**
  - Green flip → bull put spread.
  - Red flip → bear call spread.
- **Strikes:** ATM/200 wide or 100/300 out.
- **Exits:** at the histogram peak, after 4 bars, or at 15:15.
- **Prices:** real option prices, slippage and all charges.
- **Filters:** 27 conditions, scored on 2021–23 and checked on 2024–26.

**Results**
- **No filter:** every green-flip put spread loses (−₹137 to −₹276 a trade in 2024–26). Red-flip
  call spreads lost in 2021–23 and were about flat in 2024–26 (+₹62 at best).
- **Luck check:** whether a filter helps or hurts repeated from train to test only **47%** of the
  time, a coin flip. Most "enter when" rows are what luck alone produces.
- **Pairs:** the best filter pairs picked on 2021–23 made money in 2024–26 in only 4 of 12 cases.
- **Skip rules that make sense and held in both periods (green flip → put spread):**
  - after a gap up of more than 0.3%
  - before 11:15
  - when the MACD line is already above 0, or EMA 9 is above 21
  - when RSI is above 60

  All of these mean entering late in a move that has already happened. Following them reduces
  losses but doesn't turn the trade profitable.
- **Best-looking entry:** a green flip between 11:15 and 13:15, held to 15:15. It made +₹127 a
  trade on 48 trades in 2021–23 and +₹202 on 65 in 2024–26. That's a small sample and one of
  hundreds tried, so it's likely luck until paper trading proves otherwise.
- **Rules:** most entries are on the nearest weekly expiry and the trades are intraday, both
  outside AGENTS.md. Research only; not a guarantee.
