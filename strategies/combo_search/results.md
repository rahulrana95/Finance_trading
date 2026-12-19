# Combination search on real NSE option prices, 2019-2026

5,184 combinations. Every trade 7,500 units (about 115 lots), one position at a time, ROI on Rs 50 L, all charges in.

## Best on all years at once (in-sample: picked after seeing the results, over-fitted)

| Signal | Filter | Dist % | Width | Expiry | Exit | Hedge | Trades | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | Years 20%+ | Worst year | Worst trade |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TREND_UP | ret20 | 1 | 200 | near | hold | none | 71 | +20.2% | +43.0% | +27.9% | +6.4% | +4.7% | +33.4% | +29.2% | +16.7% | 5 of 8 | +4.7% | Rs -5.5 L |
| TREND_UP | ret20 | 1.5 | 200 | near | hold | none | 71 | +21.6% | +32.5% | +22.8% | +13.5% | +2.2% | +19.3% | +16.3% | +11.0% | 3 of 8 | +2.2% | Rs -0.0 L |
| MACD_UP | sma50 | 1 | 200 | near | hold | none | 51 | +19.0% | +29.4% | +11.1% | +4.1% | +6.5% | +23.3% | +20.6% | +3.6% | 3 of 8 | +3.6% | Rs -0.6 L |
| MACD_UP | ret20 | 1 | 200 | near | hold | none | 51 | +19.0% | +29.6% | +12.6% | +4.1% | +4.7% | +23.3% | +22.2% | +3.6% | 3 of 8 | +3.6% | Rs -0.6 L |
| TREND_UP | sma50 | 1 | 200 | near | hold | none | 70 | +20.6% | +37.2% | +21.1% | +5.7% | +9.2% | +29.5% | -1.2% | +14.0% | 4 of 8 | -1.2% | Rs -14.0 L |
| TREND_UP | ret20 | 2 | 200 | near | hold | none | 71 | +16.5% | +26.9% | +15.5% | +10.2% | +0.8% | +10.5% | +9.0% | +6.6% | 1 of 8 | +0.8% | Rs -0.0 L |
| EMA_UP | ret20 | 1 | 200 | near | hold | none | 30 | +9.6% | +15.2% | +15.3% | +2.3% | +0.0% | +15.1% | +10.6% | +14.3% | 0 of 8 | +0.0% | Rs -5.5 L |
| TREND_UP | ret20 | 1.5 | 100 | near | hold | none | 71 | +11.0% | +17.7% | +11.8% | +6.5% | +1.1% | +9.7% | +8.3% | +5.5% | 0 of 8 | +1.1% | Rs -0.0 L |
| EMA_UP | ret20 | 1.5 | 200 | near | hold | none | 30 | +8.2% | +12.1% | +11.7% | +11.4% | -0.1% | +7.7% | +4.2% | +10.3% | 0 of 8 | -0.1% | Rs -0.0 L |
| TREND_UP | sma50 | 3 | 200 | 6d | hold | none | 62 | +12.8% | +18.3% | +10.4% | +7.9% | +1.4% | +8.3% | +5.3% | +4.1% | 0 of 8 | +1.4% | Rs 0.0 L |
| TREND_UP | sma50 | 2 | 200 | 6d | hold | none | 62 | +22.9% | +30.7% | +18.1% | +5.1% | +4.7% | +19.0% | +5.7% | +1.6% | 2 of 8 | +1.6% | Rs -3.6 L |
| MACD_UP | sma50 | 1.5 | 200 | near | hold | none | 51 | +20.7% | +21.6% | +9.8% | +2.0% | +3.4% | +13.4% | +12.7% | +1.3% | 2 of 8 | +1.3% | Rs -0.1 L |
| MACD_UP | ret20 | 1.5 | 200 | near | hold | none | 51 | +20.8% | +21.6% | +11.1% | +2.0% | +2.2% | +13.4% | +13.5% | +1.3% | 2 of 8 | +1.3% | Rs -0.1 L |
| TREND_UP | ret20 | 1 | 100 | near | hold | none | 71 | +7.6% | +24.3% | +13.0% | -2.3% | +2.8% | +17.4% | +15.9% | +7.5% | 1 of 8 | -2.3% | Rs -6.0 L |
| EMA_UP | sma50 | 2 | 200 | 6d | hold | none | 31 | +13.1% | +9.9% | +8.5% | +10.4% | +2.2% | +6.8% | -1.6% | +7.1% | 0 of 8 | -1.6% | Rs -3.4 L |
| TREND_UP | sma50 | 2 | 200 | near | hold | none | 70 | +16.5% | +23.3% | +11.4% | +9.4% | +1.8% | +9.1% | +1.7% | +3.2% | 1 of 8 | +1.7% | Rs -3.4 L |
| EMA_UP | ret20 | 2 | 200 | near | hold | none | 30 | +6.8% | +10.8% | +8.4% | +9.0% | -0.1% | +3.8% | +2.2% | +6.5% | 0 of 8 | -0.1% | Rs -0.1 L |
| MACD_UP | sma50 | 1 | 100 | near | hold | none | 51 | +6.9% | +16.9% | +4.2% | +2.5% | +3.8% | +12.2% | +11.1% | +2.2% | 0 of 8 | +2.2% | Rs -1.4 L |
| TREND_UP | none | 3 | 200 | near | hold | none | 101 | +10.3% | +13.2% | +9.4% | +14.6% | +0.3% | +2.8% | +3.0% | +4.7% | 0 of 8 | +0.3% | Rs -1.9 L |
| MACD_UP | ret20 | 1 | 100 | near | hold | none | 51 | +6.9% | +17.1% | +4.8% | +2.5% | +2.8% | +12.2% | +12.0% | +2.2% | 0 of 8 | +2.2% | Rs -1.4 L |

## Most years at 20% or more (in-sample)

| Signal | Filter | Dist % | Width | Expiry | Exit | Hedge | Trades | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | Years 20%+ | Worst year | Worst trade |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TREND_UP | ret20 | 1 | 200 | near | hold | none | 71 | +20.2% | +43.0% | +27.9% | +6.4% | +4.7% | +33.4% | +29.2% | +16.7% | 5 of 8 | +4.7% | Rs -5.5 L |
| TREND_UP | sma50 | 1 | 200 | near | hold | none | 70 | +20.6% | +37.2% | +21.1% | +5.7% | +9.2% | +29.5% | -1.2% | +14.0% | 4 of 8 | -1.2% | Rs -14.0 L |
| TREND_UP | sma50 | 1.5 | 200 | 6d | hold | none | 62 | +29.4% | +38.2% | +22.9% | +2.6% | +8.7% | +29.2% | -8.9% | -10.6% | 4 of 8 | -10.6% | Rs -14.3 L |
| MACD_UP | none | 0.5 | 200 | near | hold | none | 74 | -16.7% | +22.2% | -5.0% | +24.7% | +10.3% | -21.4% | +42.4% | +30.2% | 4 of 8 | -21.4% | Rs -12.5 L |
| TREND_UP | sma50 | 0.5 | 200 | 6d | hold | none | 62 | +32.9% | +43.3% | -0.7% | -21.7% | +22.9% | +40.1% | -18.8% | -20.1% | 4 of 8 | -21.7% | Rs -12.8 L |
| TREND_UP | none | 2 | 200 | 6d | hold | none | 84 | +16.2% | +43.7% | +27.0% | +23.7% | -39.2% | -6.8% | +23.2% | -15.5% | 4 of 8 | -39.2% | Rs -14.4 L |
| TREND_UP | none | 1.5 | 200 | 6d | hold | none | 84 | +15.9% | +52.7% | +34.9% | +22.9% | -40.2% | +5.2% | +34.6% | -24.1% | 4 of 8 | -40.2% | Rs -14.2 L |
| TREND_UP | ret20 | 0.5 | 200 | 6d | hold | none | 62 | +28.9% | +25.4% | +24.8% | -31.4% | -10.7% | +47.2% | -13.1% | -42.3% | 4 of 8 | -42.3% | Rs -12.8 L |
| TREND_UP | ret20 | 1 | 200 | 6d | hold | none | 62 | +33.4% | +23.7% | +31.9% | -21.1% | -18.4% | +46.3% | +3.0% | -44.4% | 4 of 8 | -44.4% | Rs -13.5 L |
| MACD_UP | sma50 | 1 | 200 | near | hold | none | 51 | +19.0% | +29.4% | +11.1% | +4.1% | +6.5% | +23.3% | +20.6% | +3.6% | 3 of 8 | +3.6% | Rs -0.6 L |

## Walk-forward (honest): each year traded with the best combo of the years before it

| Year | Chosen combo (signal, filter, dist, width, expiry, exit, hedge) | Trades | ROI on Rs 50 L | Worst drop in the year | Worst trade |
|---|---|---|---|---|---|
| 2021 | MACD_DN, none, 0.5, 100, 6d, hold, far3 | 7 | -61.1% | -78.4% | Rs -11.8 L |
| 2022 | WEEK_PUT, sma50, 0.5, 200, near, hold, none | 32 | -73.1% | -80.6% | Rs -12.2 L |
| 2023 | TREND_UP, none, 1.5, 200, 6d, hold, none | 11 | -40.2% | -56.4% | Rs -14.2 L |
| 2024 | TREND_UP, sma50, 1.5, 200, near, hold, none | 10 | +17.1% | +0.0% | Rs 0.2 L |
| 2025 | TREND_UP, sma50, 1.5, 200, near, hold, none | 11 | -13.5% | -28.7% | Rs -14.3 L |
| 2026 | TREND_UP, ret20, 1, 200, near, hold, none | 8 | +16.7% | -2.4% | Rs -1.2 L |

**Out-of-sample years 6: 20%+ in 0, positive in 2, average -25.7%, worst -73.1%.**

## Walk-forward inside the pre-chosen family (27 combos: our 3 algos, put side, 1-2%, nearest expiry, hold)

| Year | Chosen combo | Trades | ROI on Rs 50 L | Worst trade |
|---|---|---|---|---|
| 2021 | TREND_UP, sma50, 1.5 | 8 | +16.9% | Rs 0.1 L |
| 2022 | TREND_UP, ret20, 1 | 6 | +6.4% | Rs -5.5 L |
| 2023 | TREND_UP, ret20, 1.5 | 5 | +2.2% | Rs -0.0 L |
| 2024 | TREND_UP, sma50, 1.5 | 10 | +17.1% | Rs 0.2 L |
| 2025 | TREND_UP, sma50, 1.5 | 11 | -13.5% | Rs -14.3 L |
| 2026 | TREND_UP, ret20, 1 | 8 | +16.7% | Rs -1.2 L |

**6 years: 20%+ in 0, positive in 5, average +7.6%, worst -13.5%.**

