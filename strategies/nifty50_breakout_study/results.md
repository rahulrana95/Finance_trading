# Nifty 50 breakouts: what predicts a good one? (2015–2026)

Breakout = close above the highest high of the last 50 days, first in 10 days. Buy next open, follow 20 days. Follow-through = +2 ATR before −1 ATR. Costs 0.45% round trip. Cut points set on 2015–2020, checked on 2021–2026.

|                            | period    |     n |   follow-through % |   20-day win % |   20-day return % |   vs Nifty % |
|:---------------------------|:----------|------:|-------------------:|---------------:|------------------:|-------------:|
| Every stock-day (baseline) | 2015–2020 | 68000 |               33.8 |           53.5 |              0.82 |         0.55 |
| Every stock-day (baseline) | 2021–2026 | 71973 |               34.7 |           53.6 |              0.98 |         0.63 |
| All breakouts              | 2015–2020 |  1047 |               32.2 |           50   |              0.47 |         0.29 |
| All breakouts              | 2021–2026 |  1165 |               31.1 |           50.9 |              0.67 |         0.2  |

Random chance for +2 ATR before −1 ATR is about 33%. t-stat of all breakouts' excess return (test): 0.08

## Each condition on its own

✅ = beats all breakouts by 3+ points of follow-through and on excess return, in BOTH periods.

| condition                                 | bucket         |   train n |   train follow% |   train excess% |   test n |   test follow% |   test excess% |   test t | holds   |
|:------------------------------------------|:---------------|----------:|----------------:|----------------:|---------:|---------------:|---------------:|---------:|:--------|
| ATR(10)/ATR(60) before: quiet vs. wild    | low (< 0.88)   |       349 |            31.8 |           -0.1  |      324 |           32.1 |           0.43 |     0.81 |         |
| ATR(10)/ATR(60) before: quiet vs. wild    | mid            |       349 |            36.7 |            0.68 |      385 |           28.8 |           0.05 |    -0.05 |         |
| ATR(10)/ATR(60) before: quiet vs. wild    | high (≥ 1.03)  |       349 |            28.1 |            0.28 |      456 |           32.2 |           0.17 |    -0.3  |         |
| Depth of the 50-day base                  | low (< 0.13)   |       349 |            31.8 |            0.2  |      522 |           31.2 |          -0.09 |    -1.36 |         |
| Depth of the 50-day base                  | mid            |       349 |            33.2 |            0.26 |      356 |           32.6 |          -0.09 |     0.14 |         |
| Depth of the 50-day base                  | high (≥ 0.18)  |       349 |            31.5 |            0.39 |      287 |           28.9 |           1.11 |     0.06 |         |
| Days since the old high was set           | low (< 3.00)   |       343 |            28.9 |           -0.38 |      357 |           28   |           0.1  |    -0.78 |         |
| Days since the old high was set           | mid            |       333 |            32.4 |            0.48 |      387 |           32.3 |           0.32 |    -0.85 |         |
| Days since the old high was set           | high (≥ 16.00) |       371 |            35   |            0.73 |      421 |           32.5 |           0.18 |     0.02 |         |
| Volume vs. 50-day average                 | low (< 1.21)   |       349 |            29.2 |           -0.01 |      354 |           31.4 |           0.27 |    -0.52 |         |
| Volume vs. 50-day average                 | mid            |       349 |            29.5 |           -0.1  |      412 |           27.9 |           0.27 |    -0.11 |         |
| Volume vs. 50-day average                 | high (≥ 1.97)  |       349 |            37.8 |            0.97 |      399 |           34.1 |           0.07 |    -0.36 |         |
| Close position in the day's range         | low (< 0.77)   |       349 |            33.5 |            1.01 |      373 |           33   |           0.81 |     0.28 |         |
| Close position in the day's range         | mid            |       349 |            31.8 |            0.2  |      354 |           30.2 |           0.18 |     0.07 |         |
| Close position in the day's range         | high (≥ 0.88)  |       349 |            31.2 |           -0.34 |      438 |           30.1 |          -0.29 |    -2.1  |         |
| How far above the level (ATRs)            | low (< 0.22)   |       349 |            30.9 |            0.36 |      388 |           30.9 |           0.27 |     0.35 |         |
| How far above the level (ATRs)            | mid            |       349 |            31.8 |            0.45 |      393 |           30   |           0.27 |    -0.91 |         |
| How far above the level (ATRs)            | high (≥ 0.57)  |       349 |            33.8 |            0.05 |      384 |           32.3 |           0.06 |    -1.11 |         |
| Distance above the 200-day average        | low (< 0.09)   |       349 |            27.5 |           -0.06 |      336 |           35.1 |           0.17 |     0.12 |         |
| Distance above the 200-day average        | mid            |       349 |            33.5 |            0.33 |      427 |           30   |           0    |    -0.95 |         |
| Distance above the 200-day average        | high (≥ 0.19)  |       349 |            35.5 |            0.59 |      402 |           28.9 |           0.45 |    -1.24 |         |
| 6-month return minus Nifty's              | low (< 0.02)   |       349 |            30.1 |            0.52 |      335 |           32.5 |           0.53 |    -0.59 |         |
| 6-month return minus Nifty's              | mid            |       349 |            31.2 |           -0.01 |      439 |           30.5 |          -0.16 |    -0.33 |         |
| 6-month return minus Nifty's              | high (≥ 0.16)  |       349 |            35.2 |            0.35 |      391 |           30.4 |           0.33 |    -0.62 |         |
| Days that tested the level (within 1%)    | low (< 5.00)   |       348 |            32.5 |            0.18 |      367 |           36.5 |           0.12 |    -0.45 |         |
| Days that tested the level (within 1%)    | mid            |       340 |            32.6 |            0.49 |      354 |           30.2 |           0.24 |    -0.18 |         |
| Days that tested the level (within 1%)    | high (≥ 13.00) |       359 |            31.5 |            0.19 |      444 |           27.3 |           0.25 |    -0.68 |         |
| Run-up in the 20 days before              | low (< 0.03)   |       349 |            37.8 |            0.76 |      374 |           28.3 |           0.26 |     0.11 |         |
| Run-up in the 20 days before              | mid            |       349 |            29.5 |            0.71 |      407 |           32.4 |           0.17 |    -0.39 |         |
| Run-up in the 20 days before              | high (≥ 0.07)  |       349 |            29.2 |           -0.61 |      384 |           32.3 |           0.19 |     0.48 |         |
| RSI(14) on breakout day                   | low (< 66.84)  |       349 |            34.1 |            0.54 |      390 |           27.4 |           0.03 |    -0.56 |         |
| RSI(14) on breakout day                   | mid            |       349 |            30.9 |            0.32 |      376 |           34   |           0.65 |     1.15 |         |
| RSI(14) on breakout day                   | high (≥ 70.23) |       349 |            31.5 |            0    |      399 |           31.8 |          -0.05 |    -1.26 |         |
| Volume in the 10 days before vs. 50-day   | low (< 0.82)   |       349 |            33.5 |            0.27 |      408 |           29.4 |           0.12 |     0.41 |         |
| Volume in the 10 days before vs. 50-day   | mid            |       349 |            32.4 |            0.91 |      373 |           31.1 |           0.68 |     0.11 |         |
| Volume in the 10 days before vs. 50-day   | high (≥ 1.02)  |       349 |            30.7 |           -0.32 |      384 |           32.8 |          -0.17 |    -0.87 |         |
| Nifty above its 200-day average           | yes            |       880 |            32.3 |            0.59 |      977 |           30   |           0.54 |     1.09 |         |
| Nifty above its 200-day average           | no             |       167 |            31.7 |           -1.33 |      188 |           36.7 |          -1.56 |    -2.99 |         |
| Also a 52-week high                       | yes            |       460 |            33.3 |            0.28 |      608 |           28.3 |           0.04 |    -1.96 |         |
| Also a 52-week high                       | no             |       587 |            31.3 |            0.29 |      557 |           34.1 |           0.38 |    -0.09 |         |
| Opened above the level (gap)              | yes            |       120 |            26.7 |            0.97 |      143 |           34.3 |           0.45 |     0.64 |         |
| Opened above the level (gap)              | no             |       927 |            32.9 |            0.2  |     1022 |           30.6 |           0.17 |    -0.94 |         |
| Narrowest range in 7 days, the day before | yes            |       132 |            28.8 |            0.45 |      169 |           30.8 |           0.19 |    -0.65 |         |
| Narrowest range in 7 days, the day before | no             |       915 |            32.7 |            0.26 |      996 |           31.1 |           0.21 |    -0.17 |         |
| Higher lows in the 10 days before         | yes            |       788 |            30.7 |           -0.24 |      853 |           32   |           0.13 |    -0.08 |         |
| Higher lows in the 10 days before         | no             |       259 |            36.7 |            1.89 |      312 |           28.5 |           0.41 |    -0.55 |         |

## Combining the conditions that held

No condition held in both periods.

## Part B: when a stock is within 3% under its 50-day high, what makes a breakout within 10 days likely?

| condition                                              |   train n |   train breakout in 10d % |   test n |   test breakout in 10d % |
|:-------------------------------------------------------|----------:|--------------------------:|---------:|-------------------------:|
| All near-high days                                     |     13040 |                      55.8 |    16290 |                     54.9 |
| ATR(10)/ATR(60) before: quiet vs. wild: low (< 0.92)   |      4347 |                      58.3 |     4774 |                     54.4 |
| ATR(10)/ATR(60) before: quiet vs. wild: high (≥ 1.08)  |      4347 |                      53.6 |     5961 |                     57.2 |
| Volume in the 10 days before vs. 50-day: low (< 0.86)  |      4347 |                      57.4 |     5520 |                     54.5 |
| Volume in the 10 days before vs. 50-day: high (≥ 1.09) |      4347 |                      55.1 |     5115 |                     56.8 |
| Days that tested the level (within 1%): low (< 8.00)   |      4139 |                      55.8 |     4729 |                     58   |
| Days that tested the level (within 1%): high (≥ 17.00) |      4396 |                      57.1 |     6224 |                     52.9 |
| 6-month return minus Nifty's: low (< 0.02)             |      4347 |                      56.6 |     5411 |                     55.4 |
| 6-month return minus Nifty's: high (≥ 0.16)            |      4347 |                      58.3 |     5091 |                     57.3 |
| Run-up in the 20 days before: low (< 0.05)             |      4347 |                      55.4 |     5779 |                     49.8 |
| Run-up in the 20 days before: high (≥ 0.09)            |      4347 |                      56.5 |     4925 |                     59.9 |
| Distance above the 200-day average: low (< 0.08)       |      4341 |                      56.2 |     4963 |                     55.7 |
| Distance above the 200-day average: high (≥ 0.18)      |      4342 |                      59.2 |     5280 |                     58.6 |
| Nifty above its 200-day average: yes                   |     11014 |                      55.8 |    14126 |                     55.4 |
| Higher lows in the 10 days before: yes                 |     10536 |                      55.2 |    13214 |                     55.5 |
| Narrowest range in 7 days, the day before: yes         |      1922 |                      56   |     2384 |                     55.6 |

## The Nifty 50 index itself

57 breakouts since 2015: follow-through 37%, 20-day win 61%, average 20-day return +0.82% after costs. With Nifty above its 200-day: 39% follow-through (n=51); below: 17% (n=6).

Stocks: today's Nifty 50, so ones that left the index are missing. Not a guarantee.

## Does the answer depend on the breakout definition? (high of N days × days held)

"random" = buying the same stocks on any day, same exits. A negative t means breakouts did worse than random days.

|   high of N days |   hold days | period   |   breakouts |   follow% |   random follow% |   excess% |   random excess% |   excess% Nifty up |   t vs random |
|-----------------:|------------:|:---------|------------:|----------:|-----------------:|----------:|-----------------:|-------------------:|--------------:|
|               20 |          10 | 2015-20  |        1549 |      27.9 |             27   |      0.13 |             0.26 |               0.26 |         -1.49 |
|               20 |          10 | 2021-26  |        1665 |      27.9 |             28.4 |      0.04 |             0.29 |               0.13 |         -1.99 |
|               20 |          20 | 2015-20  |        1549 |      33.7 |             33.8 |      0.29 |             0.55 |               0.53 |         -1.87 |
|               20 |          20 | 2021-26  |        1656 |      32.9 |             34.7 |      0.33 |             0.63 |               0.57 |         -1.46 |
|               20 |          60 | 2015-20  |        1549 |      35.2 |             36.2 |      1.31 |             1.76 |               1.38 |         -2.38 |
|               20 |          60 | 2021-26  |        1601 |      32.9 |             35.9 |      1.61 |             2.07 |               1.98 |         -1.95 |
|               50 |          10 | 2015-20  |        1052 |      26.1 |             27   |     -0.06 |             0.26 |               0.11 |         -2.43 |
|               50 |          10 | 2021-26  |        1186 |      26.3 |             28.4 |     -0.09 |             0.29 |              -0    |         -2.68 |
|               50 |          20 | 2015-20  |        1052 |      32   |             33.8 |      0.26 |             0.55 |               0.59 |         -2.08 |
|               50 |          20 | 2021-26  |        1175 |      31.1 |             34.7 |      0.24 |             0.63 |               0.54 |         -1.73 |
|               50 |          60 | 2015-20  |        1052 |      33.4 |             36.2 |      1.47 |             1.76 |               1.75 |         -2.71 |
|               50 |          60 | 2021-26  |        1141 |      30.9 |             35.9 |      1.42 |             2.07 |               1.71 |         -1.68 |
|              100 |          10 | 2015-20  |         795 |      28.3 |             27   |      0.11 |             0.26 |               0.21 |         -1.82 |
|              100 |          10 | 2021-26  |         940 |      23.7 |             28.4 |     -0.21 |             0.29 |              -0.06 |         -3.13 |
|              100 |          20 | 2015-20  |         795 |      33.8 |             33.8 |      0.25 |             0.55 |               0.5  |         -2.43 |
|              100 |          20 | 2021-26  |         931 |      28.4 |             34.7 |      0.23 |             0.63 |               0.52 |         -1.79 |
|              100 |          60 | 2015-20  |         795 |      35   |             36.2 |      1.76 |             1.76 |               2.04 |         -1.78 |
|              100 |          60 | 2021-26  |         908 |      29   |             35.9 |      1.41 |             2.07 |               1.84 |         -1.93 |
|              250 |          10 | 2015-20  |         578 |      26.6 |             27   |     -0.05 |             0.26 |               0.03 |         -2.4  |
|              250 |          10 | 2021-26  |         742 |      24.5 |             28.4 |     -0.19 |             0.29 |              -0.03 |         -3.18 |
|              250 |          20 | 2015-20  |         578 |      32.4 |             33.8 |      0.16 |             0.55 |               0.4  |         -2.29 |
|              250 |          20 | 2021-26  |         740 |      28.9 |             34.7 |      0.16 |             0.63 |               0.44 |         -2.18 |
|              250 |          60 | 2015-20  |         578 |      33.2 |             36.2 |      1.44 |             1.76 |               1.8  |         -1.6  |
|              250 |          60 | 2021-26  |         728 |      29.7 |             35.9 |      1.9  |             2.07 |               2.43 |         -1.87 |
