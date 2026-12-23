# Can we predict a Nifty 50 index breakout or support break? (2008–2026)

Up-break: close above the N-day high; down-break: close below the N-day low; first in 10 days. **Held** = no close back through the level in 10 days. **Follow** = 2 ATR in the break's direction before 1 ATR against, within 20 days (random ≈ 33%). **20d right** = 20 days later the index is further in the break's direction. Cut points from 2008–2016 (train), checked on 2017–2026 (test).


### 20-day breakout (up): what predicts held (not a false break)?

All: train 50% (n=48), test 35% (n=60). ✅ = 5+ points better than all breaks in both periods.

| condition                                  | bucket         |   train n |   train % |   test n |   test % | holds   |
|:-------------------------------------------|:---------------|----------:|----------:|---------:|---------:|:--------|
| Nifty vs its 200-day average               | low (< 0.03)   |        16 |        50 |       18 |       33 |         |
| Nifty vs its 200-day average               | mid            |        16 |        69 |       27 |       41 | ✅       |
| Nifty vs its 200-day average               | high (≥ 0.09)  |        16 |        31 |       15 |       27 |         |
| Nifty's 50-day change                      | low (< 0.00)   |        16 |        69 |       15 |       47 | ✅       |
| Nifty's 50-day change                      | mid            |        16 |        56 |       30 |       37 |         |
| Nifty's 50-day change                      | high (≥ 0.08)  |        16 |        25 |       15 |       20 |         |
| India VIX level                            | low (< 16.02)  |        16 |        50 |       39 |       36 |         |
| India VIX level                            | mid            |        16 |        56 |       17 |       35 |         |
| India VIX level                            | high (≥ 21.86) |        16 |        44 |        4 |       25 |         |
| VIX change over 5 days                     | low (< -0.09)  |        16 |        50 |       16 |       44 |         |
| VIX change over 5 days                     | mid            |        16 |        44 |       21 |       29 |         |
| VIX change over 5 days                     | high (≥ -0.03) |        16 |        56 |       23 |       35 |         |
| ATR(10)/ATR(60): quiet vs. wild            | low (< 0.85)   |        16 |        19 |       19 |       26 |         |
| ATR(10)/ATR(60): quiet vs. wild            | mid            |        16 |        69 |       21 |       38 |         |
| ATR(10)/ATR(60): quiet vs. wild            | high (≥ 1.00)  |        16 |        62 |       20 |       40 | ✅       |
| RSI(14)                                    | low (< 61.47)  |        16 |        56 |       13 |       31 |         |
| RSI(14)                                    | mid            |        16 |        50 |       16 |       31 |         |
| RSI(14)                                    | high (≥ 64.70) |        16 |        44 |       31 |       39 |         |
| Days since the level was set               | low (< 2.00)   |        15 |        47 |       23 |       22 |         |
| Days since the level was set               | mid            |        16 |        56 |       21 |       43 | ✅       |
| Days since the level was set               | high (≥ 12.00) |        17 |        47 |       16 |       44 |         |
| Days that tested the level (within 0.5%)   | low (< 1.00)   |         9 |        56 |        2 |        0 |         |
| Days that tested the level (within 0.5%)   | mid            |        23 |        48 |       27 |       41 |         |
| Days that tested the level (within 0.5%)   | high (≥ 4.67)  |        16 |        50 |       31 |       32 |         |
| Close position in the day's range          | low (< 0.85)   |        16 |        50 |       28 |       25 |         |
| Close position in the day's range          | mid            |        16 |        44 |       18 |       39 |         |
| Close position in the day's range          | high (≥ 0.91)  |        16 |        56 |       14 |       50 | ✅       |
| Share of stocks above their 50-day (2013+) | low (< 0.60)   |         8 |        75 |       19 |       37 |         |
| Share of stocks above their 50-day (2013+) | mid            |         6 |        50 |       21 |       29 |         |
| Share of stocks above their 50-day (2013+) | high (≥ 0.74)  |         7 |        43 |       20 |       40 |         |

### 20-day breakout (up): what predicts follow-through?

All: train 33% (n=48), test 40% (n=60). ✅ = 5+ points better than all breaks in both periods.

| condition                                  | bucket         |   train n |   train % |   test n |   test % | holds   |
|:-------------------------------------------|:---------------|----------:|----------:|---------:|---------:|:--------|
| Nifty vs its 200-day average               | low (< 0.03)   |        16 |        25 |       18 |       44 |         |
| Nifty vs its 200-day average               | mid            |        16 |        44 |       27 |       41 |         |
| Nifty vs its 200-day average               | high (≥ 0.09)  |        16 |        31 |       15 |       33 |         |
| Nifty's 50-day change                      | low (< 0.00)   |        16 |        50 |       15 |       53 | ✅       |
| Nifty's 50-day change                      | mid            |        16 |        38 |       30 |       43 |         |
| Nifty's 50-day change                      | high (≥ 0.08)  |        16 |        12 |       15 |       20 |         |
| India VIX level                            | low (< 16.02)  |        16 |        44 |       39 |       44 |         |
| India VIX level                            | mid            |        16 |        25 |       17 |       35 |         |
| India VIX level                            | high (≥ 21.86) |        16 |        31 |        4 |       25 |         |
| VIX change over 5 days                     | low (< -0.09)  |        16 |        44 |       16 |       50 | ✅       |
| VIX change over 5 days                     | mid            |        16 |        25 |       21 |       43 |         |
| VIX change over 5 days                     | high (≥ -0.03) |        16 |        31 |       23 |       30 |         |
| ATR(10)/ATR(60): quiet vs. wild            | low (< 0.85)   |        16 |        12 |       19 |       32 |         |
| ATR(10)/ATR(60): quiet vs. wild            | mid            |        16 |        50 |       21 |       48 | ✅       |
| ATR(10)/ATR(60): quiet vs. wild            | high (≥ 1.00)  |        16 |        38 |       20 |       40 |         |
| RSI(14)                                    | low (< 61.47)  |        16 |        44 |       13 |       46 | ✅       |
| RSI(14)                                    | mid            |        16 |        44 |       16 |       44 |         |
| RSI(14)                                    | high (≥ 64.70) |        16 |        12 |       31 |       35 |         |
| Days since the level was set               | low (< 2.00)   |        15 |        47 |       23 |       35 |         |
| Days since the level was set               | mid            |        16 |        25 |       21 |       43 |         |
| Days since the level was set               | high (≥ 12.00) |        17 |        29 |       16 |       44 |         |
| Days that tested the level (within 0.5%)   | low (< 1.00)   |         9 |        33 |        2 |        0 |         |
| Days that tested the level (within 0.5%)   | mid            |        23 |        39 |       27 |       52 | ✅       |
| Days that tested the level (within 0.5%)   | high (≥ 4.67)  |        16 |        25 |       31 |       32 |         |
| Close position in the day's range          | low (< 0.85)   |        16 |        31 |       28 |       36 |         |
| Close position in the day's range          | mid            |        16 |        38 |       18 |       44 |         |
| Close position in the day's range          | high (≥ 0.91)  |        16 |        31 |       14 |       43 |         |
| Share of stocks above their 50-day (2013+) | low (< 0.60)   |         8 |        38 |       19 |       47 |         |
| Share of stocks above their 50-day (2013+) | mid            |         6 |        67 |       21 |       38 |         |
| Share of stocks above their 50-day (2013+) | high (≥ 0.74)  |         7 |        29 |       20 |       35 |         |

### 20-day support break (down): what predicts held (not a false break)?

All: train 25% (n=40), test 23% (n=43). ✅ = 5+ points better than all breaks in both periods.

| condition                                  | bucket         |   train n |   train % |   test n |   test % | holds   |
|:-------------------------------------------|:---------------|----------:|----------:|---------:|---------:|:--------|
| Nifty vs its 200-day average               | low (< -0.04)  |        13 |        23 |       10 |       20 |         |
| Nifty vs its 200-day average               | mid            |        13 |        38 |       13 |       31 | ✅       |
| Nifty vs its 200-day average               | high (≥ 0.03)  |        14 |        14 |       20 |       20 |         |
| Nifty's 50-day change                      | low (< -0.05)  |        13 |        31 |       10 |       40 |         |
| Nifty's 50-day change                      | mid            |        13 |        31 |       24 |       25 |         |
| Nifty's 50-day change                      | high (≥ 0.03)  |        14 |        14 |        9 |        0 |         |
| India VIX level                            | low (< 18.45)  |        13 |        15 |       26 |       27 |         |
| India VIX level                            | mid            |        13 |        38 |        9 |       11 |         |
| India VIX level                            | high (≥ 22.47) |        14 |        21 |        8 |       25 |         |
| VIX change over 5 days                     | low (< 0.06)   |        13 |        15 |       12 |       17 |         |
| VIX change over 5 days                     | mid            |        13 |        23 |       10 |       30 |         |
| VIX change over 5 days                     | high (≥ 0.13)  |        14 |        36 |       21 |       24 |         |
| ATR(10)/ATR(60): quiet vs. wild            | low (< 0.86)   |        13 |        15 |        9 |       22 |         |
| ATR(10)/ATR(60): quiet vs. wild            | mid            |        13 |        38 |       19 |       26 |         |
| ATR(10)/ATR(60): quiet vs. wild            | high (≥ 1.05)  |        14 |        21 |       15 |       20 |         |
| RSI(14)                                    | low (< 35.18)  |        13 |        23 |       15 |       33 |         |
| RSI(14)                                    | mid            |        13 |        38 |       15 |       27 |         |
| RSI(14)                                    | high (≥ 40.22) |        14 |        14 |       13 |        8 |         |
| Days since the level was set               | low (< 1.00)   |        12 |        17 |       11 |       36 |         |
| Days since the level was set               | mid            |        12 |        33 |       12 |       42 | ✅       |
| Days since the level was set               | high (≥ 10.00) |        16 |        25 |       20 |        5 |         |
| Days that tested the level (within 0.5%)   | low (< 1.00)   |         5 |        20 |        6 |        0 |         |
| Days that tested the level (within 0.5%)   | mid            |        20 |        20 |       21 |       14 |         |
| Days that tested the level (within 0.5%)   | high (≥ 4.00)  |        15 |        33 |       16 |       44 | ✅       |
| Close position in the day's range          | low (< 0.11)   |        13 |        46 |       11 |       27 |         |
| Close position in the day's range          | mid            |        13 |        15 |        9 |       22 |         |
| Close position in the day's range          | high (≥ 0.19)  |        14 |        14 |       23 |       22 |         |
| Share of stocks above their 50-day (2013+) | low (< 0.28)   |         7 |        29 |       14 |       43 |         |
| Share of stocks above their 50-day (2013+) | mid            |         5 |        40 |       15 |       20 |         |
| Share of stocks above their 50-day (2013+) | high (≥ 0.45)  |         7 |        29 |       14 |        7 |         |

### 20-day support break (down): what predicts follow-through?

All: train 42% (n=40), test 28% (n=43). ✅ = 5+ points better than all breaks in both periods.

| condition                                  | bucket         |   train n |   train % |   test n |   test % | holds   |
|:-------------------------------------------|:---------------|----------:|----------:|---------:|---------:|:--------|
| Nifty vs its 200-day average               | low (< -0.04)  |        13 |        38 |       10 |       20 |         |
| Nifty vs its 200-day average               | mid            |        13 |        31 |       13 |       23 |         |
| Nifty vs its 200-day average               | high (≥ 0.03)  |        14 |        57 |       20 |       35 | ✅       |
| Nifty's 50-day change                      | low (< -0.05)  |        13 |        23 |       10 |       30 |         |
| Nifty's 50-day change                      | mid            |        13 |        54 |       24 |       25 |         |
| Nifty's 50-day change                      | high (≥ 0.03)  |        14 |        50 |        9 |       33 |         |
| India VIX level                            | low (< 18.45)  |        13 |        46 |       26 |       23 |         |
| India VIX level                            | mid            |        13 |        38 |        9 |       33 |         |
| India VIX level                            | high (≥ 22.47) |        14 |        43 |        8 |       38 |         |
| VIX change over 5 days                     | low (< 0.06)   |        13 |        46 |       12 |       33 |         |
| VIX change over 5 days                     | mid            |        13 |        54 |       10 |       20 |         |
| VIX change over 5 days                     | high (≥ 0.13)  |        14 |        29 |       21 |       29 |         |
| ATR(10)/ATR(60): quiet vs. wild            | low (< 0.86)   |        13 |        31 |        9 |       22 |         |
| ATR(10)/ATR(60): quiet vs. wild            | mid            |        13 |        62 |       19 |       26 |         |
| ATR(10)/ATR(60): quiet vs. wild            | high (≥ 1.05)  |        14 |        36 |       15 |       33 |         |
| RSI(14)                                    | low (< 35.18)  |        13 |         8 |       15 |       33 |         |
| RSI(14)                                    | mid            |        13 |        62 |       15 |       20 |         |
| RSI(14)                                    | high (≥ 40.22) |        14 |        57 |       13 |       31 |         |
| Days since the level was set               | low (< 1.00)   |        12 |        50 |       11 |       55 |         |
| Days since the level was set               | mid            |        12 |        25 |       12 |       33 |         |
| Days since the level was set               | high (≥ 10.00) |        16 |        50 |       20 |       10 |         |
| Days that tested the level (within 0.5%)   | low (< 1.00)   |         5 |        40 |        6 |        0 |         |
| Days that tested the level (within 0.5%)   | mid            |        20 |        40 |       21 |       33 |         |
| Days that tested the level (within 0.5%)   | high (≥ 4.00)  |        15 |        47 |       16 |       31 |         |
| Close position in the day's range          | low (< 0.11)   |        13 |        31 |       11 |       36 |         |
| Close position in the day's range          | mid            |        13 |        46 |        9 |       33 |         |
| Close position in the day's range          | high (≥ 0.19)  |        14 |        50 |       23 |       22 |         |
| Share of stocks above their 50-day (2013+) | low (< 0.28)   |         7 |        29 |       14 |       36 |         |
| Share of stocks above their 50-day (2013+) | mid            |         5 |        40 |       15 |       27 |         |
| Share of stocks above their 50-day (2013+) | high (≥ 0.45)  |         7 |        57 |       14 |       21 |         |

## How often breaks work

| event                       | period   |   n |   held % |   follow % |   follow % random day |   20d right % |   20d right % random day |
|:----------------------------|:---------|----:|---------:|-----------:|----------------------:|--------------:|-------------------------:|
| 20-day breakout (up)        | 2008–16  |  48 |       50 |         33 |                    34 |            60 |                       55 |
| 20-day breakout (up)        | 2017–26  |  60 |       35 |         40 |                    36 |            65 |                       63 |
| 20-day support break (down) | 2008–16  |  40 |       25 |         42 |                    33 |            40 |                       45 |
| 20-day support break (down) | 2017–26  |  43 |       23 |         28 |                    33 |            30 |                       37 |
| 50-day breakout (up)        | 2008–16  |  35 |       40 |         31 |                    34 |            71 |                       55 |
| 50-day breakout (up)        | 2017–26  |  50 |       34 |         34 |                    36 |            66 |                       63 |
| 50-day support break (down) | 2008–16  |  24 |       12 |         12 |                    33 |            42 |                       45 |
| 50-day support break (down) | 2017–26  |  20 |       30 |         35 |                    33 |            35 |                       37 |

## Conditions that held in both periods (20- and 50-day)

| event     | outcome                  | condition                                | bucket         |   train n |   train % |   test n |   test % |
|:----------|:-------------------------|:-----------------------------------------|:---------------|----------:|----------:|---------:|---------:|
| 20-day up | held (not a false break) | Nifty vs its 200-day average             | mid            |        16 |        69 |       27 |       41 |
| 20-day up | held (not a false break) | Nifty's 50-day change                    | low (< 0.00)   |        16 |        69 |       15 |       47 |
| 20-day up | held (not a false break) | ATR(10)/ATR(60): quiet vs. wild          | high (≥ 1.00)  |        16 |        62 |       20 |       40 |
| 20-day up | held (not a false break) | Days since the level was set             | mid            |        16 |        56 |       21 |       43 |
| 20-day up | held (not a false break) | Close position in the day's range        | high (≥ 0.91)  |        16 |        56 |       14 |       50 |
| 20-day up | follow-through           | Nifty's 50-day change                    | low (< 0.00)   |        16 |        50 |       15 |       53 |
| 20-day up | follow-through           | VIX change over 5 days                   | low (< -0.09)  |        16 |        44 |       16 |       50 |
| 20-day up | follow-through           | ATR(10)/ATR(60): quiet vs. wild          | mid            |        16 |        50 |       21 |       48 |
| 20-day up | follow-through           | RSI(14)                                  | low (< 61.47)  |        16 |        44 |       13 |       46 |
| 20-day up | follow-through           | Days that tested the level (within 0.5%) | mid            |        23 |        39 |       27 |       52 |
| 20-day dn | held (not a false break) | Nifty vs its 200-day average             | mid            |        13 |        38 |       13 |       31 |
| 20-day dn | held (not a false break) | Days since the level was set             | mid            |        12 |        33 |       12 |       42 |
| 20-day dn | held (not a false break) | Days that tested the level (within 0.5%) | high (≥ 4.00)  |        15 |        33 |       16 |       44 |
| 20-day dn | follow-through           | Nifty vs its 200-day average             | high (≥ 0.03)  |        14 |        57 |       20 |       35 |
| 50-day up | held (not a false break) | VIX change over 5 days                   | high (≥ -0.01) |        12 |        58 |       20 |       40 |
| 50-day up | held (not a false break) | ATR(10)/ATR(60): quiet vs. wild          | high (≥ 0.94)  |        12 |        58 |       23 |       39 |
| 50-day up | held (not a false break) | Close position in the day's range        | high (≥ 0.91)  |        12 |        58 |       15 |       40 |
| 50-day up | follow-through           | India VIX level                          | low (< 15.82)  |        12 |        58 |       32 |       41 |
| 50-day up | follow-through           | VIX change over 5 days                   | high (≥ -0.01) |        12 |        50 |       20 |       40 |
| 50-day up | follow-through           | ATR(10)/ATR(60): quiet vs. wild          | high (≥ 0.94)  |        12 |        58 |       23 |       43 |
| 50-day up | follow-through           | RSI(14)                                  | high (≥ 68.43) |        12 |        42 |       15 |       47 |

## Part B: Nifty within 1.5% of the 20-day level: will it break within 10 days?

| condition                                                              |   train n |   train break % |   test n |   test break % | holds   |
|:-----------------------------------------------------------------------|----------:|----------------:|---------:|---------------:|:--------|
| Near the 20-day high: all                                              |       540 |              65 |      911 |             71 |         |
| Near the high: Nifty vs its 200-day average low (< 0.04)               |       180 |              66 |      293 |             72 |         |
| Near the high: Nifty vs its 200-day average high (≥ 0.10)              |       180 |              58 |      219 |             77 |         |
| Near the high: Nifty's 50-day change low (< 0.03)                      |       180 |              67 |      243 |             74 |         |
| Near the high: Nifty's 50-day change high (≥ 0.07)                     |       180 |              66 |      298 |             74 |         |
| Near the high: India VIX level low (< 16.10)                           |       180 |              58 |      676 |             70 |         |
| Near the high: India VIX level high (≥ 19.98)                          |       180 |              69 |       97 |             74 |         |
| Near the high: VIX change over 5 days low (< -0.06)                    |       180 |              66 |      272 |             71 |         |
| Near the high: VIX change over 5 days high (≥ -0.00)                   |       180 |              63 |      375 |             69 |         |
| Near the high: ATR(10)/ATR(60): quiet vs. wild low (< 0.84)            |       180 |              62 |      294 |             72 |         |
| Near the high: ATR(10)/ATR(60): quiet vs. wild high (≥ 0.99)           |       180 |              69 |      349 |             71 |         |
| Near the high: RSI(14) low (< 59.54)                                   |       180 |              57 |      303 |             64 |         |
| Near the high: RSI(14) high (≥ 64.97)                                  |       180 |              74 |      317 |             78 | ✅       |
| Near the high: Days that tested the level (within 0.5%) low (< 6.00)   |       179 |              63 |      249 |             72 |         |
| Near the high: Days that tested the level (within 0.5%) high (≥ 10.00) |       204 |              67 |      489 |             71 |         |
| Near the 20-day low: all                                               |       276 |              62 |      385 |             54 |         |
| Near the low: Nifty vs its 200-day average low (< -0.02)               |        91 |              68 |       96 |             69 | ✅       |
| Near the low: Nifty vs its 200-day average high (≥ 0.05)               |        91 |              59 |      120 |             37 |         |
| Near the low: Nifty's 50-day change low (< -0.04)                      |        92 |              72 |       80 |             61 | ✅       |
| Near the low: Nifty's 50-day change high (≥ 0.03)                      |        92 |              50 |       93 |             32 |         |
| Near the low: India VIX level low (< 16.92)                            |        92 |              62 |      302 |             53 |         |
| Near the low: India VIX level high (≥ 21.14)                           |        94 |              59 |       35 |             57 |         |
| Near the low: VIX change over 5 days low (< 0.01)                      |        92 |              59 |      129 |             53 |         |
| Near the low: VIX change over 5 days high (≥ 0.09)                     |        92 |              70 |       95 |             52 |         |
| Near the low: ATR(10)/ATR(60): quiet vs. wild low (< 0.91)             |        92 |              55 |      103 |             59 |         |
| Near the low: ATR(10)/ATR(60): quiet vs. wild high (≥ 1.08)            |        92 |              66 |      131 |             53 |         |
| Near the low: RSI(14) low (< 36.32)                                    |        92 |              65 |       86 |             69 |         |
| Near the low: RSI(14) high (≥ 43.88)                                   |        92 |              43 |      123 |             40 |         |
| Near the low: Days that tested the level (within 0.5%) low (< 2.00)    |        75 |              48 |       99 |             44 |         |
| Near the low: Days that tested the level (within 0.5%) high (≥ 6.00)   |        97 |              65 |      145 |             57 |         |

Index data from Yahoo. Not a guarantee.
