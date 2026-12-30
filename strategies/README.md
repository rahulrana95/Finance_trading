# Strategies

One folder per trading setup that has left pure research and can be run to give a signal.
Each folder holds the rules, the runnable signal, its data, its run log, and the research
behind it.

Stages: **Research** → **Paper** (8+ weeks, AGENTS.md §3) → **Live, manual** → app code with
full tests (ENGINEERING.md, TESTING.md). Nothing here sends orders.

| Strategy | What it does | Stage |
|---|---|---|
| [Cross Pilot: Nifty 50 9-21 EMA Cross Spread](nifty50_9_21_ema_cross_spread_cross_pilot/) | Nifty EMA 9/21 daily cross → hedged credit spread to the next weekly expiry | Research, paper candidate (needs an owner rule change) |
| [Green Flip: Nifty 50 MACD Flip Spread](nifty50_macd_flip_spread_green_flip/) | Nifty daily MACD histogram closes green after red → bull put spread to the next weekly expiry | Research, paper candidate (needs an owner rule change) |
| [Trend Rider: Nifty 50 Trend Put Spread](nifty50_trend_put_spread_trend_rider/) | Both signals, put side only, Nifty above its close 20 days ago → bull put spread 1% below, 200 wide, nearest expiry; `backtest.py` reproduces the combo search | Research, paper candidate (needs an owner rule change) |
| [Swing Pilot: Nifty 50 EMA Two-Way Spread](nifty50_ema_two_way_spread_swing_pilot/) | EMA 9/21 cross both ways with the 20-day trend: up → bull put spread 1% below, down → bear call spread 1% above; `backtest.py` reproduces the test | Research |
| [Up Pilot: Nifty 50 EMA Up Spread](nifty50_ema_up_spread_up_pilot/) | Swing Pilot with puts only | Research |

Cross-strategy check on real option prices: [portfolio_2026/](portfolio_2026/).

- `large_cap_combos/`: research, 352 rule combos on large caps. Momentum top 5 on the reliable 20 made about 22%/yr in 2021–26 (hindsight); the walk-forward rule made 6.4%.
- `pattern_study/`: research, 12 chart setups on the Nifty 500 vs a random baseline (train 2013–20, test 2021–26). Only buy-the-dip in an uptrend (RSI 2 < 10 above the 200-day) beat it in both halves (+0.45%/trade); breakouts lost as 10-day trades; per-stock "favourite patterns" did not persist; sector leaders 22.3%/yr vs 25.3% for all stocks.
- `single_stock/`: research, 759 pattern combinations on one stock (ICICI Bank). The only 90%+ win rates come from a tiny target with a wide stop, which also wins 87% on random days and loses money; 9 EMA rules had no edge.
- `momentum_rotation/`: research, monthly top-20 momentum (≤2 per industry, ≤6-month hold, cash when Nifty < 200-day): 20%/yr on 200 liquid stocks, 10–15% on the 100 largest (less survivorship bias), worst fall about −25%.
- `stocks_momentum_rotation_momentum_rider/`: **Momentum Rider**, the monthly signal for the rotation above: 20 strongest liquid stocks with half the capital, cash when Nifty < 200-day, sell within 6 months. Backtest of every entry and exit: 13.9%/yr, worst fall −10.0% (expect about 10%). Paper candidate.
- `nifty50_breakout_study/`: research, which conditions predict a good breakout in Nifty 50 stocks. None held in both 2015–20 and 2021–26; breakouts did worse than random days in all 24 definitions tested. Avoid breakouts when Nifty is below its 200-day average.
- `nifty_index_breaks/`: research, can Nifty index breakouts or support breaks be predicted (2008–2026)? No: most breaks reverse within 10 days (support breaks 70–88%), follow-through is no better than a random day, and no condition beat luck. Breaks can be anticipated, but not whether they will work. Follow-up: a next-week 0.12-delta bull put spread sold on a support break won 27 of 27 (2019–26, +₹470/lot avg) but crossed its strike in about 5% of 2008–26 support breaks on a VIX estimate; paper candidate only.
- `nifty_atm_spreads/`: research only (ATM delta is above the 0.12 limit). Sell an ATM put or call spread after a pattern? The top 2019–22 patterns (74–82% won) failed in 2023–26 (0–2 of 10 profitable); no reliable pattern. Follow-up: 4-week spreads (ATM or 0.12 delta) after EMA 9/21, SMA 20/200 and MACD combos lost money in 2023–26 in every case.
- `intraday_macd30/`: research only, 30-minute MACD histogram flips and zero crosses on Nifty: price stayed within 20 points of the signal side less often than at random bars (2026: 47–56% vs 55–61%; 2021–25 the same). A search of 3,220 30-minute rules found no winning formula; RSI(14) above 70 → up for 1–4 bars is a weak lead, but with real option prices and costs every defined-risk version loses money (2024–26).
- `intraday_search/`: research, 130,815 intraday option-selling combos on 1-min prices. Walk-forward picks earn about +1%/yr; expiry-day momentum spreads (+4%/yr at 1% risk, found with hindsight) need a forward test.
- `index_search/`: research, 252 simple signal combos on 5 indices. Only Nifty holds up (walk-forward +8.3%/yr).
