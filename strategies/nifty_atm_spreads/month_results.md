# 4-week Nifty credit spreads after trend signals (2019–2026)

**Research only**: the rules allow next-week expiry only, and ATM breaks the 0.12 delta limit. Expiry ≥ 25 days, hedge 200 points out, real NSE closing prices, all costs, held to expiry, rupees per 65 units. One trade per expiry (first signal day in each cycle). Combos ranked on 2019–22, checked on 2023–26.


## Sell ATM put spread, 4 weeks (Nifty stays up)

No signal (first day of each cycle): 2019–22 117 trades, 57% won, -1048 ₹ avg; 2023–26 197 trades, 51% won, -2154 ₹ avg. Average credit 51 pts, short 0.1% away.

| signals | train trades | train won % | train ₹ avg | test trades | test won % | test ₹ avg | test worst ₹ | total ₹ 2019–26 | profitable in test |
|---|---|---|---|---|---|---|---|---|---|
| MACD > signal | 67 | 64 | -173 | 115 | 49 | -2216 | -16833 | -266405 |  |
| close > SMA 20 + MACD > signal | 65 | 62 | -472 | 109 | 50 | -2163 | -16833 | -266396 |  |
| EMA 9 > 21 + MACD > signal | 59 | 63 | -481 | 97 | 52 | -1872 | -16833 | -209899 |  |
| EMA 9 > 21 + close > SMA 20 + MACD > signal | 59 | 63 | -481 | 94 | 51 | -1912 | -16833 | -208059 |  |
| close > SMA 200 + MACD > signal | 53 | 62 | -481 | 89 | 49 | -2230 | -16833 | -223963 |  |
| close > SMA 20 + close > SMA 200 + MACD > signal | 53 | 60 | -702 | 85 | 48 | -2341 | -16833 | -236166 |  |
| EMA 9 > 21 + close > SMA 200 + MACD > signal | 50 | 60 | -780 | 80 | 52 | -1788 | -16833 | -182019 |  |
| MACD > signal + MACD > 0 | 55 | 60 | -800 | 90 | 51 | -1707 | -16833 | -197641 |  |

## Sell ATM call spread, 4 weeks (Nifty stays down)

No signal (first day of each cycle): 2019–22 124 trades, 40% won, -3211 ₹ avg; 2023–26 200 trades, 41% won, -2004 ₹ avg. Average credit 81 pts, short 0.1% away.

| signals | train trades | train won % | train ₹ avg | test trades | test won % | test ₹ avg | test worst ₹ | total ₹ 2019–26 | profitable in test |
|---|---|---|---|---|---|---|---|---|---|
| close < SMA 20 + MACD < signal | 52 | 50 | -1117 | 99 | 42 | -1463 | -10138 | -202912 |  |
| MACD < signal | 75 | 49 | -1294 | 127 | 41 | -1769 | -13729 | -321739 |  |
| close < SMA 20 | 60 | 48 | -1458 | 109 | 44 | -1211 | -10138 | -219499 |  |
| EMA 9 < 21 + close < SMA 20 + MACD < signal | 37 | 43 | -1489 | 79 | 46 | -1290 | -10271 | -156964 |  |
| EMA 9 < 21 + MACD < signal | 38 | 42 | -1642 | 83 | 45 | -1403 | -10271 | -178883 |  |
| EMA 9 < 21 + close < SMA 20 | 44 | 43 | -1756 | 86 | 48 | -1010 | -10271 | -164154 |  |
| close < SMA 20 + close < SMA 200 + MACD < signal | 17 | 41 | -2033 | 41 | 51 | -832 | -9877 | -68655 |  |
| EMA 9 < 21 | 49 | 41 | -2079 | 101 | 44 | -1528 | -12039 | -256149 |  |

## Sell delta 0.12 put spread, 4 weeks (Nifty stays up)

No signal (first day of each cycle): 2019–22 88 trades, 72% won, -61 ₹ avg; 2023–26 161 trades, 76% won, -401 ₹ avg. Average credit 10 pts, short 5.2% away.

| signals | train trades | train won % | train ₹ avg | test trades | test won % | test ₹ avg | test worst ₹ | total ₹ 2019–26 | profitable in test |
|---|---|---|---|---|---|---|---|---|---|
| close > SMA 20 | 64 | 77 | +168 | 116 | 80 | -343 | -14264 | -29051 |  |
| EMA 9 > 21 + close > SMA 20 | 57 | 77 | +167 | 98 | 81 | -445 | -14264 | -34062 |  |
| close > SMA 20 + SMA 20 > SMA 200 | 47 | 77 | +151 | 88 | 81 | -415 | -14264 | -29419 |  |
| close > SMA 20 + close > SMA 200 + SMA 20 > SMA 200 | 47 | 77 | +151 | 88 | 81 | -415 | -14264 | -29419 |  |
| EMA 9 > 21 + close > SMA 20 + SMA 20 > SMA 200 | 42 | 76 | +136 | 77 | 82 | -514 | -14264 | -33842 |  |
| close > SMA 20 + close > SMA 200 | 54 | 78 | +129 | 93 | 81 | -401 | -14264 | -30355 |  |
| close > SMA 20 + SMA 20 > SMA 200 + MACD > 0 | 41 | 76 | +106 | 76 | 84 | -344 | -14264 | -21833 |  |
| EMA 9 > 21 + close > SMA 20 + close > SMA 200 | 48 | 77 | +105 | 82 | 82 | -492 | -14264 | -35323 |  |

## Sell delta 0.12 call spread, 4 weeks (Nifty stays down)

No signal (first day of each cycle): 2019–22 81 trades, 74% won, -741 ₹ avg; 2023–26 155 trades, 74% won, -965 ₹ avg. Average credit 9 pts, short 5.5% away.

| signals | train trades | train won % | train ₹ avg | test trades | test won % | test ₹ avg | test worst ₹ | total ₹ 2019–26 | profitable in test |
|---|---|---|---|---|---|---|---|---|---|
| close < SMA 20 + MACD < 0 | 32 | 72 | -422 | 60 | 78 | -458 | -12311 | -40985 |  |
| EMA 9 < 21 + close < SMA 20 + MACD < 0 | 32 | 72 | -422 | 60 | 78 | -458 | -12311 | -40985 |  |
| close < SMA 20 + MACD < signal + MACD < 0 | 26 | 77 | -507 | 55 | 82 | -53 | -12306 | -16105 |  |
| MACD < signal | 53 | 75 | -694 | 97 | 77 | -507 | -27910 | -85922 |  |
| close < SMA 20 | 47 | 66 | -768 | 80 | 74 | -982 | -27910 | -114614 |  |
| EMA 9 < 21 + MACD < 0 | 36 | 69 | -771 | 66 | 76 | -929 | -12700 | -89054 |  |
| EMA 9 < 21 + close < SMA 20 | 35 | 69 | -795 | 66 | 77 | -640 | -12311 | -70089 |  |
| close < SMA 20 + close < SMA 200 + MACD < 0 | 17 | 71 | -799 | 37 | 84 | -121 | -12311 | -18083 |  |

## Luck check

| strike | sell | top combos profitable in test | all combos profitable in test |
|---|---|---|---|
| ATM | put | 0 of 8 | 0% |
| ATM | call | 0 of 8 | 0% |
| delta 0.12 | put | 0 of 8 | 0% |
| delta 0.12 | call | 0 of 8 | 12% |

About 48 expiries per half, so each combo has 12–45 trades: ±10–15 points of error on every win rate. Past results; not a guarantee.
