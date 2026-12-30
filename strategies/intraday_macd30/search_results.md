# 30-minute Nifty: search for a rule that beats random timing

**Research only.** Train 2021-05..2023, test 2024..2026-07, fresh = Yahoo 30-minute bars 2026-10..12. Random = all bars at the same time of day with the same hold. Seller WIN = ends no more than 20 pts against. Index points only, no options or costs.


## Best 15 by the seller score (WIN % above random) in 2021–2023

| rule | train n | train WIN | train vs random | test n | test WIN | test vs random | fresh n | fresh vs random | held in test |
|---|---|---|---|---|---|---|---|---|---|
| gap down > 0.3% + Friday → bet DOWN, hold to close | 228 | 79% | +17 | 214 | 60% | -5 | 36 | -26 |  |
| day up > 0.5% so far + Wednesday → bet UP, hold 8 bars | 337 | 84% | +16 | 301 | 68% | +4 | 26 | -25 | ✅ |
| gap down > 0.3% + Friday → bet DOWN, hold 8 bars | 228 | 79% | +15 | 214 | 63% | -2 | 36 | -29 |  |
| day up > 0.5% so far + Wednesday → bet UP, hold to close | 337 | 83% | +15 | 301 | 68% | +4 | 26 | -25 | ✅ |
| RSI(14) > 70 + Friday → bet UP, hold to close | 157 | 80% | +13 | 161 | 74% | +12 | 27 | +16 | ✅ |
| RSI(14) > 70 + breaks opening-range high (first time) → bet DOWN, hold 1 bar | 94 | 95% | +13 | 62 | 74% | +0 | 7 | -38 | ✅ |
| RSI(14) > 70 + Friday → bet UP, hold 4 bars | 157 | 83% | +13 | 161 | 76% | +10 | 27 | +23 | ✅ |
| day up > 0.5% so far + Wednesday → bet UP, hold 4 bars | 337 | 84% | +13 | 301 | 69% | +2 | 26 | -22 | ✅ |
| RSI(2) < 10 + day flat (±0.2%) → bet DOWN, hold to close | 161 | 76% | +12 | 184 | 64% | -3 | 5 | -47 |  |
| RSI(2) < 10 + day flat (±0.2%) → bet DOWN, hold 8 bars | 161 | 77% | +12 | 184 | 65% | -1 | 5 | -53 |  |
| RSI(14) > 70 + Friday → bet UP, hold 8 bars | 157 | 79% | +12 | 161 | 75% | +12 | 27 | +18 | ✅ |
| RSI(14) > 70 + Wednesday → bet UP, hold 8 bars | 213 | 79% | +12 | 120 | 68% | +6 | 15 | -24 | ✅ |
| RSI(14) > 70 + Wednesday → bet UP, hold to close | 213 | 77% | +11 | 120 | 68% | +6 | 15 | -21 | ✅ |
| RSI(14) > 70 + Monday → bet UP, hold 4 bars | 232 | 81% | +11 | 193 | 78% | +13 | 12 | -0 | ✅ |
| RSI(14) > 70 + Monday → bet UP, hold 8 bars | 232 | 78% | +11 | 193 | 66% | +5 | 12 | +12 | ✅ |

Luck check: 11 of 15 top picks beat random in the test years; of ALL 3220 rules, 44% beat random in the test years. Fresh 2026-10..12: 4 of 15 beat random.


## Best 15 by the buyer score (avg pts above random) in 2021–2023

| rule | train n | train avg pts | train vs random | test n | test avg pts | test vs random | fresh n | fresh vs random | held in test |
|---|---|---|---|---|---|---|---|---|---|
| gap down > 0.3% + Tuesday → bet UP, hold to close | 192 | +37.8 | +37.2 | 156 | -3.7 | -2.6 | 0 | - |  |
| gap down > 0.3% + Friday → bet DOWN, hold to close | 228 | +34.0 | +34.7 | 214 | +6.2 | +5.1 | 36 | -78.0 | ✅ |
| gap down > 0.3% + Tuesday → bet UP, hold 8 bars | 192 | +34.4 | +34.0 | 156 | -6.1 | -5.3 | 0 | - |  |
| gap up > 0.3% + day down > 0.5% so far → bet UP, hold to close | 102 | +34.4 | +33.7 | 75 | -7.1 | -5.7 | 15 | -110.5 |  |
| day down > 0.5% so far + Tuesday → bet UP, hold to close | 167 | +30.1 | +29.4 | 215 | -25.4 | -24.3 | 15 | +35.0 |  |
| gap up > 0.3% + day down > 0.5% so far → bet UP, hold 8 bars | 102 | +29.5 | +28.9 | 75 | -9.8 | -8.4 | 15 | -99.2 |  |
| gap down > 0.3% + Friday → bet DOWN, hold 8 bars | 228 | +27.5 | +27.8 | 214 | +6.6 | +5.8 | 36 | -74.9 | ✅ |
| day down > 0.5% so far + Tuesday → bet UP, hold 8 bars | 167 | +28.0 | +27.6 | 215 | -26.2 | -25.3 | 15 | +34.2 |  |
| 3 down bars in a row + Tuesday → bet UP, hold to close | 156 | +24.2 | +23.7 | 199 | -12.5 | -11.6 | 12 | -8.2 |  |
| RSI(14) < 30 + Thursday → bet DOWN, hold to close | 98 | +21.9 | +22.5 | 112 | +0.6 | -0.3 | 2 | -135.7 |  |
| RSI(2) < 10 + Tuesday → bet UP, hold to close | 153 | +22.9 | +22.3 | 233 | -14.1 | -13.2 | 16 | +8.3 |  |
| RSI(2) < 10 + Tuesday → bet UP, hold 8 bars | 153 | +22.6 | +22.3 | 233 | -13.6 | -13.1 | 16 | +2.5 |  |
| 3 down bars in a row + Tuesday → bet UP, hold 8 bars | 156 | +21.4 | +21.2 | 199 | -8.5 | -8.1 | 12 | -0.9 |  |
| RSI(14) > 70 + Monday → bet UP, hold to close | 232 | +21.4 | +20.8 | 193 | +8.4 | +9.5 | 12 | +78.9 | ✅ |
| gap up > 0.3% + Wednesday → bet DOWN, hold to close | 540 | +20.1 | +20.8 | 300 | -11.6 | -12.7 | 37 | +80.0 |  |

Luck check: 3 of 15 top picks beat random in the test years; of ALL 3220 rules, 50% beat random in the test years. Fresh 2026-10..12: 6 of 15 beat random.

Research only; not a guarantee.
