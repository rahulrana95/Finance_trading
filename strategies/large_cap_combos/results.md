# Large caps: rule combinations on the most reliable stocks

Each year's 'reliable 20' (chosen from the 5 years before it):

- 2018: PIDILITIND, KOTAKBANK, IGL, RELIANCE, HDFCBANK, MARUTI, ASIANPAINT, HINDUNILVR, ZEEL, POWERGRID, EICHERMOT, M&M, BRITANNIA, BAJAJ-AUTO, GODREJCP, BAJAJHLDNG, TCS, HCLTECH, ITC, NESTLEIND
- 2021: NESTLEIND, ASIANPAINT, PIDILITIND, HDFCBANK, HCLTECH, HINDUNILVR, POWERGRID, TCS, RELIANCE, KOTAKBANK, INFY, ULTRACEMCO, TORNTPHARM, BAJAJ-AUTO, TECHM, BRITANNIA, TRENT, MUTHOOTFIN, BIOCON, SOLARINDS
- 2024: NESTLEIND, PIDILITIND, SUNPHARMA, HDFCBANK, BHARTIARTL, SIEMENS, HINDUNILVR, TITAN, TATACONSUM, RELIANCE, POWERGRID, BRITANNIA, TORNTPHARM, ASIANPAINT, VBL, BAJAJ-AUTO, TCS, PFC, CIPLA, SOLARINDS
- 2026: BHARTIARTL, ICICIBANK, HDFCBANK, PIDILITIND, SBIN, M&M, GRASIM, LT, EICHERMOT, TVSMOTOR, BEL, COALINDIA, BOSCHLTD, NTPC, CUMMINSIND, SUNPHARMA, ITC, CIPLA, MARUTI, TORNTPHARM

## Honest result: walk-forward (combo chosen each January from earlier years only)

Rule fixed in advance: highest CAGR / max drawdown, drawdown smaller than 25%.

| Year | Chosen combo | Return | Nifty 50 |
|---|---|---|---|
| 2021 | `reliable20|dip_10|above100|none|M` | +10.1% | +24.1% |
| 2022 | `reliable20|dip_10|above100|none|Q` | +5.2% | +4.3% |
| 2023 | `reliable20|dip_10|above100|none|Q` | +5.9% | +20.0% |
| 2024 | `reliable20|dip_10|above100|none|Q` | +5.2% | +8.8% |
| 2025 | `reliable20|dip_10|above100|none|Q` | +5.9% | +10.5% |
| 2026 | `reliable20|dip_10|above100|none|Q` | +5.8% | -1.5% |

Walk-forward CAGR +6.4%, max drawdown -3%; Nifty 50 same period CAGR +10.8%, max drawdown -17%.

## All 352 combos, 2021-2026 (hindsight view: for context only)

- CAGR above 20%: 90; above 20% with drawdown under 25%: 42; above 20% with no losing year: 44
- Nifty 50 2021-2026: CAGR +10.8%, max drawdown -17%

### Top 15 by CAGR

| Combo (universe, pick, stock filter, market filter, rebalance) | CAGR 21-26 | Max DD | Losing yrs | Worst yr | CAGR 18-20 |
|---|---|---|---|---|---|
| `all_large|mom12_5|none|none|Q` | +45.2% | -36% | 0 | +9% | +22.1% |
| `all_large|mom12_5|ema50_200|none|Q` | +45.2% | -36% | 0 | +9% | +22.1% |
| `all_large|mom12_5|none|none|M` | +45.1% | -39% | 0 | +3% | +12.0% |
| `all_large|mom12_5|above200|nifty200|M` | +44.8% | -22% | 0 | +6% | +4.1% |
| `all_large|mom12_5|ema50_200|none|M` | +43.8% | -39% | 0 | +4% | +12.6% |
| `all_large|mom12_5|above200|none|M` | +42.3% | -37% | 1 | -9% | +10.0% |
| `all_large|mom12_5|above200|none|Q` | +41.0% | -28% | 0 | +0% | +16.7% |
| `all_large|mom12_5|ema50_200|nifty200|M` | +40.5% | -39% | 0 | +8% | +7.8% |
| `all_large|mom12_5|none|nifty200|M` | +40.5% | -39% | 0 | +8% | +7.8% |
| `all_large|mom12_5|above100|none|Q` | +38.3% | -39% | 1 | -14% | +13.7% |
| `all_large|mom12_5|above100|nifty200|M` | +36.6% | -23% | 0 | +7% | +8.4% |
| `all_large|mom12_10|above200|nifty200|M` | +35.5% | -14% | 0 | +11% | +9.2% |
| `all_large|mom12_5|above100|none|M` | +34.8% | -38% | 2 | -11% | +14.0% |
| `all_large|mom12_10|none|none|M` | +34.7% | -26% | 1 | -1% | +10.4% |
| `all_large|mom12_10|above200|none|M` | +34.2% | -25% | 1 | -5% | +13.3% |

### Top 15 by CAGR with drawdown under 20%

| Combo (universe, pick, stock filter, market filter, rebalance) | CAGR 21-26 | Max DD | Losing yrs | Worst yr | CAGR 18-20 |
|---|---|---|---|---|---|
| `all_large|mom12_10|above200|nifty200|M` | +35.5% | -14% | 0 | +11% | +9.2% |
| `all_large|mom6_10|above200|nifty200|M` | +33.7% | -18% | 0 | +3% | +9.3% |
| `all_large|mom12_10|above100|nifty200|M` | +33.5% | -17% | 0 | +9% | +11.0% |
| `all_large|all|ema50_200|nifty200|M` | +24.3% | -13% | 0 | +5% | +5.6% |
| `all_large|all|above200|nifty200|M` | +24.2% | -12% | 0 | +6% | +4.6% |
| `all_large|all|above100|nifty200|M` | +23.2% | -13% | 0 | +5% | +4.6% |
| `all_large|all|none|nifty200|M` | +22.8% | -13% | 0 | +4% | +3.7% |
| `reliable20|mom6_5|above100|nifty200|M` | +22.4% | -14% | 0 | +2% | +0.7% |
| `reliable20|mom12_5|none|nifty200|M` | +22.4% | -18% | 1 | -5% | +5.2% |
| `reliable20|mom6_5|none|none|Q` | +22.2% | -19% | 1 | -1% | +22.1% |
| `reliable20|mom12_5|ema50_200|nifty200|M` | +21.8% | -18% | 1 | -7% | +5.2% |
| `reliable20|mom6_5|above200|none|Q` | +21.8% | -19% | 1 | -3% | +14.7% |
| `reliable20|mom6_5|none|none|M` | +21.6% | -19% | 1 | -2% | +3.5% |
| `reliable20|mom6_5|ema50_200|none|Q` | +21.5% | -19% | 1 | -5% | +18.1% |
| `reliable20|mom6_5|ema50_200|none|M` | +21.1% | -18% | 1 | -4% | +2.7% |

### Yearly returns of a few reference combos

| Combo | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|
| Nifty 50 | +24% | +4% | +20% | +9% | +11% | -2% |
| `reliable20|all|none|none|M` | +29% | -4% | +36% | +15% | +9% | +10% |
| `reliable20|mom12_10|none|nifty200|M` | +37% | -7% | +36% | +29% | +9% | +7% |
| `reliable20|lowvol_10|none|none|M` | +32% | -4% | +25% | +3% | +11% | +13% |
| `all_large|mom12_10|none|nifty200|M` | +51% | +25% | +58% | +46% | +13% | +13% |
| `all_large|mom12_5|none|none|Q` | +115% | +18% | +78% | +64% | +9% | +15% |
