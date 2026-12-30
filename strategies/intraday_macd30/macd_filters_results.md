# 30-minute MACD flips sold with a hedge: when to enter, when not

Rupees per trade, 1 lot (65), real 1-minute option prices, slippage and all charges. Train 2021-05..2023, test 2024..2026-07. Research only; not a guarantee.


## 1. All flips, no filter

| signal | spread | exit | train trades | train avg Rs | train win % | test trades | test avg Rs | test win % | test worst Rs |
|---|---|---|---|---|---|---|---|---|---|
| green → bull put spread | ATM/200 | 15:15 | 235 | -78 | 59% | 231 | -248 | 54% | -10,543 |
| green → bull put spread | ATM/200 | 4 bars | 235 | -182 | 50% | 231 | -276 | 48% | -8,502 |
| green → bull put spread | ATM/200 | peak | 235 | -151 | 43% | 231 | -175 | 42% | -7,161 |
| green → bull put spread | OTM 100/300 | 15:15 | 235 | -28 | 60% | 231 | -194 | 56% | -9,662 |
| green → bull put spread | OTM 100/300 | 4 bars | 235 | -104 | 49% | 231 | -200 | 48% | -6,415 |
| green → bull put spread | OTM 100/300 | peak | 235 | -102 | 42% | 231 | -137 | 41% | -3,701 |
| red → bear call spread | ATM/200 | 15:15 | 240 | -222 | 48% | 224 | +41 | 54% | -7,103 |
| red → bear call spread | ATM/200 | 4 bars | 240 | -213 | 45% | 224 | -156 | 49% | -5,665 |
| red → bear call spread | ATM/200 | peak | 240 | -225 | 41% | 224 | -69 | 42% | -3,977 |
| red → bear call spread | OTM 100/300 | 15:15 | 240 | -187 | 48% | 224 | +62 | 54% | -6,341 |
| red → bear call spread | OTM 100/300 | 4 bars | 240 | -200 | 42% | 224 | -84 | 48% | -4,385 |
| red → bear call spread | OTM 100/300 | peak | 240 | -191 | 37% | 224 | -40 | 42% | -2,379 |

## 2. ENTER only when (helped in both periods) — sorted by test gain

| signal | spread | exit | filter | train n | train avg Rs | vs all (train) | test n | test avg Rs | vs all (test) | test win % |
|---|---|---|---|---|---|---|---|---|---|---|
| green → bull put spread | ATM/200 | 15:15 | 11:15-13:15 | 48 | +127 | +206 | 65 | +202 | +450 | 60% |
| red → bear call spread | OTM 100/300 | 15:15 | big flip (|hist| > 2x median) | 49 | -157 | +30 | 63 | +416 | +353 | 70% |
| green → bull put spread | ATM/200 | 4 bars | big flip (|hist| > 2x median) | 47 | +38 | +221 | 66 | +73 | +349 | 50% |
| red → bear call spread | ATM/200 | 15:15 | big flip (|hist| > 2x median) | 49 | -209 | +13 | 63 | +382 | +341 | 63% |
| green → bull put spread | ATM/200 | 4 bars | 11:15-13:15 | 48 | -149 | +33 | 65 | +49 | +325 | 55% |
| green → bull put spread | ATM/200 | peak | big flip (|hist| > 2x median) | 47 | +24 | +175 | 66 | +128 | +303 | 45% |
| green → bull put spread | OTM 100/300 | 15:15 | 11:15-13:15 | 48 | +112 | +139 | 65 | +107 | +301 | 63% |
| green → bull put spread | OTM 100/300 | 4 bars | big flip (|hist| > 2x median) | 47 | +20 | +124 | 66 | +50 | +249 | 53% |
| green → bull put spread | OTM 100/300 | 15:15 | big flip (|hist| > 2x median) | 47 | +42 | +69 | 66 | +54 | +248 | 62% |
| green → bull put spread | ATM/200 | peak | 11:15-13:15 | 48 | -65 | +86 | 65 | +69 | +244 | 40% |
| red → bear call spread | OTM 100/300 | 4 bars | expiry day | 55 | -83 | +117 | 50 | +157 | +242 | 60% |
| red → bear call spread | ATM/200 | peak | expiry day | 55 | -10 | +216 | 50 | +155 | +224 | 60% |
| red → bear call spread | OTM 100/300 | peak | expiry day | 55 | -102 | +89 | 50 | +179 | +220 | 56% |
| red → bear call spread | ATM/200 | 15:15 | expiry day | 55 | -142 | +80 | 50 | +254 | +213 | 70% |
| red → bear call spread | ATM/200 | 15:15 | before 11:15 | 79 | -159 | +63 | 94 | +252 | +211 | 62% |
| green → bull put spread | OTM 100/300 | 4 bars | 11:15-13:15 | 48 | -78 | +25 | 65 | -4 | +196 | 52% |
| green → bull put spread | ATM/200 | peak | gap down > 0.3% | 38 | -76 | +75 | 31 | +15 | +189 | 48% |
| green → bull put spread | ATM/200 | 15:15 | EMA 9 below 21 | 128 | +0 | +78 | 141 | -59 | +189 | 56% |
| green → bull put spread | ATM/200 | 4 bars | VIX < 13 | 70 | -102 | +80 | 76 | -89 | +187 | 57% |
| green → bull put spread | OTM 100/300 | peak | big flip (|hist| > 2x median) | 47 | -3 | +100 | 66 | +50 | +187 | 47% |
| red → bear call spread | ATM/200 | 15:15 | RSI < 40 | 56 | -183 | +39 | 60 | +204 | +163 | 60% |
| green → bull put spread | OTM 100/300 | 15:15 | EMA 9 below 21 | 128 | +43 | +71 | 141 | -35 | +159 | 56% |
| red → bear call spread | OTM 100/300 | 15:15 | before 11:15 | 79 | -24 | +163 | 94 | +218 | +156 | 67% |
| green → bull put spread | ATM/200 | 15:15 | MACD line below 0 | 129 | -3 | +76 | 145 | -94 | +154 | 55% |
| green → bull put spread | OTM 100/300 | 15:15 | MACD line below 0 | 129 | +43 | +70 | 145 | -44 | +150 | 56% |
| red → bear call spread | ATM/200 | 4 bars | expiry day | 55 | +83 | +296 | 50 | -6 | +150 | 66% |
| red → bear call spread | OTM 100/300 | peak | day down > 0.5% so far | 51 | -42 | +150 | 47 | +109 | +149 | 49% |
| green → bull put spread | OTM 100/300 | 4 bars | VIX < 13 | 70 | -78 | +25 | 76 | -56 | +144 | 59% |
| red → bear call spread | OTM 100/300 | 15:15 | RSI < 40 | 56 | -142 | +45 | 60 | +203 | +141 | 62% |
| red → bear call spread | ATM/200 | peak | 1 day to expiry | 47 | -138 | +87 | 41 | +67 | +136 | 51% |

Of these, 35 have a POSITIVE test average after costs.

## 3. DO NOT enter when (hurt in both periods) — worst first

| signal | spread | exit | filter | train n | train avg Rs | vs all (train) | test n | test avg Rs | vs all (test) | test win % |
|---|---|---|---|---|---|---|---|---|---|---|
| green → bull put spread | ATM/200 | 15:15 | gap up > 0.3% | 87 | -118 | -40 | 56 | -583 | -335 | 39% |
| green → bull put spread | OTM 100/300 | 15:15 | gap up > 0.3% | 87 | -94 | -66 | 56 | -512 | -318 | 50% |
| red → bear call spread | ATM/200 | 15:15 | after 13:15 | 80 | -361 | -139 | 66 | -273 | -313 | 47% |
| green → bull put spread | ATM/200 | 15:15 | before 11:15 | 127 | -118 | -40 | 110 | -552 | -304 | 50% |
| green → bull put spread | ATM/200 | 15:15 | EMA 9 above 21 | 107 | -172 | -94 | 90 | -544 | -296 | 50% |
| green → bull put spread | ATM/200 | 15:15 | MACD line above 0 | 106 | -170 | -92 | 86 | -507 | -259 | 51% |
| green → bull put spread | OTM 100/300 | 15:15 | MACD line above 0 | 106 | -113 | -85 | 86 | -447 | -253 | 56% |
| green → bull put spread | OTM 100/300 | 15:15 | EMA 9 above 21 | 107 | -112 | -85 | 90 | -444 | -250 | 56% |
| green → bull put spread | ATM/200 | 4 bars | before 11:15 | 127 | -206 | -24 | 110 | -521 | -245 | 41% |
| red → bear call spread | ATM/200 | peak | after 13:15 | 80 | -310 | -84 | 66 | -234 | -165 | 45% |
| green → bull put spread | ATM/200 | 4 bars | MACD line above 0 | 106 | -186 | -4 | 86 | -429 | -153 | 47% |
| green → bull put spread | ATM/200 | peak | daily MACD green | 114 | -172 | -22 | 101 | -312 | -137 | 40% |
| red → bear call spread | OTM 100/300 | peak | VIX < 13 | 72 | -244 | -53 | 77 | -168 | -128 | 34% |
| red → bear call spread | ATM/200 | peak | 2+ days to expiry | 138 | -341 | -116 | 133 | -195 | -126 | 32% |
| red → bear call spread | OTM 100/300 | 4 bars | VIX < 13 | 72 | -202 | -2 | 77 | -209 | -124 | 43% |
| green → bull put spread | ATM/200 | peak | before 11:15 | 127 | -167 | -16 | 110 | -293 | -118 | 39% |
| red → bear call spread | ATM/200 | 4 bars | after 13:15 | 80 | -361 | -148 | 66 | -273 | -117 | 47% |
| red → bear call spread | ATM/200 | peak | VIX < 13 | 72 | -235 | -10 | 77 | -185 | -116 | 34% |
| red → bear call spread | OTM 100/300 | 15:15 | after 13:15 | 80 | -367 | -180 | 66 | -45 | -107 | 38% |
| red → bear call spread | OTM 100/300 | 15:15 | VIX < 13 | 72 | -336 | -149 | 77 | -41 | -103 | 52% |
| red → bear call spread | OTM 100/300 | peak | 2+ days to expiry | 138 | -249 | -58 | 133 | -137 | -96 | 34% |
| green → bull put spread | OTM 100/300 | 15:15 | RSI > 60 | 89 | -131 | -104 | 72 | -290 | -96 | 54% |
| green → bull put spread | ATM/200 | 15:15 | RSI > 60 | 89 | -141 | -63 | 72 | -338 | -91 | 50% |
| green → bull put spread | ATM/200 | 15:15 | 1 day to expiry | 39 | -223 | -144 | 52 | -333 | -85 | 52% |
| red → bear call spread | OTM 100/300 | 4 bars | 2+ days to expiry | 138 | -246 | -47 | 133 | -168 | -84 | 44% |
| red → bear call spread | ATM/200 | 15:15 | 2+ days to expiry | 138 | -278 | -56 | 133 | -42 | -83 | 47% |
| green → bull put spread | ATM/200 | peak | RSI > 60 | 89 | -170 | -19 | 72 | -253 | -79 | 40% |
| green → bull put spread | OTM 100/300 | peak | 1 day to expiry | 39 | -150 | -48 | 52 | -211 | -74 | 38% |
| red → bear call spread | ATM/200 | 4 bars | 2+ days to expiry | 138 | -332 | -119 | 133 | -226 | -70 | 43% |
| green → bull put spread | ATM/200 | 15:15 | VIX 13-17 | 78 | -107 | -29 | 113 | -314 | -67 | 51% |

Luck check: a filter's direction (helps/hurts) repeated from train to test in 47% of 306 cases (50% = coin flip).


## 4. Best pair of filters picked on train, checked on test

| signal | spread | exit | filters | train n | train avg Rs | test n | test avg Rs | test total Rs |
|---|---|---|---|---|---|---|---|---|
| green → bull put spread | ATM/200 | 15:15 | 11:15-13:15 + Nifty above 20-day avg | 26 | +532 | 38 | +352 | +13,391 |
| green → bull put spread | ATM/200 | 4 bars | 11:15-13:15 + Nifty above 20-day avg | 26 | +319 | 38 | -4 | -155 |
| green → bull put spread | ATM/200 | peak | Nifty below 20-day avg + gap up > 0.3% | 37 | +211 | 24 | -129 | -3,107 |
| green → bull put spread | OTM 100/300 | 15:15 | 11:15-13:15 + Nifty above 20-day avg | 26 | +245 | 38 | +144 | +5,476 |
| green → bull put spread | OTM 100/300 | 4 bars | 11:15-13:15 + Nifty above 20-day avg | 26 | +146 | 38 | -57 | -2,167 |
| green → bull put spread | OTM 100/300 | peak | Nifty below 20-day avg + gap up > 0.3% | 37 | +133 | 24 | -160 | -3,838 |
| red → bear call spread | ATM/200 | 15:15 | before 11:15 + Nifty below 20-day avg | 39 | +625 | 45 | -196 | -8,820 |
| red → bear call spread | ATM/200 | 4 bars | MACD line below 0 + VIX 13-17 | 27 | +328 | 45 | -66 | -2,959 |
| red → bear call spread | ATM/200 | peak | daily MACD red + gap down > 0.3% | 26 | +299 | 26 | -404 | -10,501 |
| red → bear call spread | OTM 100/300 | 15:15 | before 11:15 + Nifty below 20-day avg | 39 | +531 | 45 | -176 | -7,898 |
| red → bear call spread | OTM 100/300 | 4 bars | MACD line below 0 + VIX 13-17 | 27 | +236 | 45 | +3 | +154 |
| red → bear call spread | OTM 100/300 | peak | RSI < 40 + before 11:15 | 29 | +218 | 40 | +143 | +5,714 |
