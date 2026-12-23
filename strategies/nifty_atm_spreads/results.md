# Nifty ATM credit spreads: any pattern that reliably pays? (2019–2026)

**Research only.** An ATM short leg has delta ≈ 0.5; AGENTS.md allows at most 0.12. Real NSE closing prices, all costs, held to expiry. ATM short, hedge 200 points out. Rupees per 65 units. Patterns ranked on 2019–2022 (at least 20 trades), top 10 checked on 2023–2026.


## nearest expiry, sell ATM put spread (bet Nifty stays up)

Every day: 2019–22 986 trades, 67% won, +94 ₹ avg; 2023–26 968 trades, 60% won, -701 ₹ avg. Average credit 55 pts on 200 wide.

| pattern | train n | train won % | train ₹ avg | test n | test won % | test ₹ avg | test worst ₹ | profitable in test |
|---|---|---|---|---|---|---|---|---|
| below 200-day + EMA 9 > 21 | 82 | 76 | +1420 | 81 | 43 | -1894 | -10304 |  |
| 3+ down days + close below 20-day low | 31 | 81 | +1466 | 26 | 65 | -171 | -10505 |  |
| below 200-day + 3+ down days | 41 | 80 | +1430 | 46 | 59 | -994 | -10304 |  |
| RSI(14) > 65 + rose > 1% today | 42 | 79 | +1267 | 25 | 56 | -732 | -9678 |  |
| rose > 1% today + 5 days up > 2% | 65 | 72 | +1055 | 24 | 50 | -740 | -9678 |  |
| fell > 1% today + VIX > 18 | 96 | 74 | +1022 | 19 | 68 | +363 | -9799 | ✅ |
| 3+ down days + fell > 1% today | 38 | 74 | +1035 | 24 | 58 | -1052 | -9811 |  |
| 3+ up days + rose > 1% today | 37 | 76 | +1037 | 21 | 62 | +711 | -9678 | ✅ |
| EMA 9 < 21 + rose > 1% today | 64 | 75 | +1018 | 34 | 56 | -1008 | -9672 |  |
| RSI(2) > 90 + rose > 1% today | 56 | 75 | +956 | 35 | 60 | -148 | -9678 |  |

## nearest expiry, sell ATM call spread (bet Nifty stays down)

Every day: 2019–22 986 trades, 56% won, -624 ₹ avg; 2023–26 968 trades, 60% won, -30 ₹ avg. Average credit 69 pts on 200 wide.

| pattern | train n | train won % | train ₹ avg | test n | test won % | test ₹ avg | test worst ₹ | profitable in test |
|---|---|---|---|---|---|---|---|---|
| EMA 9 < 21 + 3+ up days | 29 | 76 | +1211 | 29 | 45 | -1492 | -9144 |  |
| below 200-day + VIX rose 10%+ in 5 days | 56 | 62 | +366 | 52 | 48 | -1101 | -10002 |  |
| RSI(14) > 65 + VIX > 18 | 118 | 64 | +237 | 9 | 89 | +3736 | -4612 |  |
| above 200-day + 3+ down days | 78 | 60 | +100 | 71 | 69 | +1076 | -8410 | ✅ |
| VIX < 13 | 51 | 61 | +24 | 424 | 63 | +181 | -10659 | ✅ |
| above 200-day + VIX < 13 | 51 | 61 | +24 | 365 | 62 | -4 | -10659 |  |
| RSI(2) < 10 + RSI(14) < 40 | 61 | 64 | -60 | 64 | 67 | +788 | -9237 | ✅ |
| below 200-day + RSI(14) < 40 | 71 | 59 | -100 | 105 | 55 | -289 | -10089 |  |
| RSI(2) > 90 + VIX > 18 | 102 | 63 | -149 | 9 | 56 | -939 | -8986 |  |
| above 200-day + RSI(2) > 90 | 174 | 59 | -165 | 156 | 50 | -1182 | -9747 |  |

## next week expiry, sell ATM put spread (bet Nifty stays up)

Every day: 2019–22 978 trades, 67% won, +220 ₹ avg; 2023–26 964 trades, 58% won, -1110 ₹ avg. Average credit 61 pts on 200 wide.

| pattern | train n | train won % | train ₹ avg | test n | test won % | test ₹ avg | test worst ₹ | profitable in test |
|---|---|---|---|---|---|---|---|---|
| VIX > 18 + close above 20-day high | 58 | 81 | +2001 | 4 | 50 | -2691 | -9601 |  |
| 3+ down days + fell > 1% today | 38 | 82 | +1873 | 24 | 46 | -2505 | -9811 |  |
| below 200-day + RSI(14) > 65 | 21 | 76 | +1813 | 7 | 43 | -3056 | -9559 |  |
| fell > 1% today + close below 20-day low | 30 | 80 | +1665 | 26 | 58 | -959 | -9754 |  |
| RSI(14) > 65 + rose > 1% today | 42 | 79 | +1572 | 25 | 60 | -712 | -9678 |  |
| fell > 1% today + VIX > 18 | 93 | 78 | +1519 | 19 | 58 | -1480 | -9754 |  |
| below 200-day + EMA 9 > 21 | 81 | 74 | +1466 | 81 | 42 | -2937 | -9559 |  |
| RSI(14) > 65 + VIX > 18 | 118 | 78 | +1513 | 9 | 33 | -2708 | -9601 |  |
| 3+ down days + close below 20-day low | 31 | 81 | +1519 | 26 | 58 | -893 | -9720 |  |
| RSI(14) > 65 + 3+ up days | 111 | 78 | +1482 | 76 | 57 | -1236 | -10122 |  |

## next week expiry, sell ATM call spread (bet Nifty stays down)

Every day: 2019–22 980 trades, 52% won, -862 ₹ avg; 2023–26 964 trades, 55% won, -173 ₹ avg. Average credit 81 pts on 200 wide.

| pattern | train n | train won % | train ₹ avg | test n | test won % | test ₹ avg | test worst ₹ | profitable in test |
|---|---|---|---|---|---|---|---|---|
| VIX < 13 | 51 | 65 | +462 | 423 | 59 | +201 | -9262 | ✅ |
| above 200-day + VIX < 13 | 51 | 65 | +462 | 364 | 55 | -224 | -9262 |  |
| below 200-day + VIX rose 10%+ in 5 days | 54 | 61 | +409 | 52 | 42 | -1679 | -8067 |  |
| EMA 9 < 21 + 3+ up days | 27 | 59 | -181 | 29 | 41 | -2047 | -8086 |  |
| below 200-day + RSI(14) < 40 | 67 | 55 | -186 | 105 | 57 | +138 | -8150 | ✅ |
| EMA 9 > 21 + VIX < 13 | 41 | 59 | -238 | 292 | 62 | +581 | -9262 | ✅ |
| EMA 9 < 21 + RSI(2) < 10 | 74 | 58 | -246 | 73 | 63 | +895 | -8354 | ✅ |
| RSI(14) < 40 + VIX rose 10%+ in 5 days | 63 | 56 | -295 | 53 | 60 | +478 | -7916 | ✅ |
| above 200-day + 3+ down days | 78 | 54 | -319 | 71 | 55 | +16 | -8118 | ✅ |
| EMA 9 < 21 + VIX rose 10%+ in 5 days | 85 | 55 | -374 | 78 | 54 | -494 | -8067 |  |

## Luck check

| expiry | sell | top 10 still profitable in test | share of ALL patterns profitable in test |
|---|---|---|---|
| nearest | put | 2 | 33% |
| nearest | call | 3 | 31% |
| next week | put | 0 | 13% |
| next week | call | 6 | 44% |

If the top patterns stay profitable no more often than patterns in general, the ranking found luck, not a pattern. Past results; not a guarantee.
