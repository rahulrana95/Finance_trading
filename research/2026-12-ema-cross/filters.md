# Option B: warning signs for a move of more than 1% against, and ATM direction

Crosses 2016 to 2026, from the cross close to the next weekly expiry. Rules picked on 2016–2021 (train), then checked unchanged on 2022–2026 (test).

## Baseline (no filter)

- All: 102 crosses, >1% against 41 (40%), worst 9.38%, expiry close on cross side 55 (54%)
- Train: 45 crosses, >1% against 19 (42%), worst 9.38%, expiry close on cross side 23 (51%)
- Test: 57 crosses, >1% against 22 (39%), worst 3.22%, expiry close on cross side 32 (56%)

## Each indicator: average in good crosses vs crosses that went more than 1% against (all years)

| Indicator | Good crosses | Bad crosses |
|---|---|---|
| India VIX | 15.91 | 16.93 |
| VIX change 5 days % | -1.23 | 7.30 |
| RSI 14 (cross side) | 57.19 | 57.82 |
| ADX 14 | 19.76 | 18.76 |
| ATR 14 % of price | 1.20 | 1.28 |
| Cross-day range % | 1.08 | 1.37 |
| Cross-day body % (cross side) | 0.39 | 0.55 |
| Close vs EMA21 % (cross side) | 1.33 | 1.61 |
| 5-day move % (cross side) | 2.08 | 2.58 |
| MACD line (cross side) | -0.06 | -0.09 |
| MACD histogram (cross side) | 0.22 | 0.29 |
| Close vs SMA200 % (cross side) | 0.98 | -1.30 |
| Trading days to expiry | 2.44 | 3.56 |
| Up cross (1) / down (0) | 0.61 | 0.34 |

## Best single-indicator rules on train, checked on test

| Rule | Train | Test |
|---|---|---|
| keep if Trading days to expiry ≤ 2.00 | 21 crosses, >1% against 4 (19%), worst 1.71%, expiry close on cross side 13 (62%) | 22 crosses, >1% against 5 (23%), worst 2.42%, expiry close on cross side 15 (68%) |
| keep if Up cross (1) / down (0) ≥ 1.00 | 22 crosses, >1% against 6 (27%), worst 3.21%, expiry close on cross side 16 (73%) | 29 crosses, >1% against 8 (28%), worst 3.22%, expiry close on cross side 20 (69%) |
| keep if MACD histogram (cross side) ≤ 0.18 | 18 crosses, >1% against 5 (28%), worst 2.50%, expiry close on cross side 10 (56%) | 22 crosses, >1% against 5 (23%), worst 2.90%, expiry close on cross side 16 (73%) |
| keep if VIX change 5 days % ≤ -0.30 | 18 crosses, >1% against 5 (28%), worst 4.55%, expiry close on cross side 12 (67%) | 30 crosses, >1% against 10 (33%), worst 3.22%, expiry close on cross side 19 (63%) |
| keep if MACD line (cross side) ≥ -0.10 | 23 crosses, >1% against 7 (30%), worst 4.03%, expiry close on cross side 12 (52%) | 32 crosses, >1% against 11 (34%), worst 2.90%, expiry close on cross side 20 (62%) |
| keep if 5-day move % (cross side) ≤ 2.62 | 27 crosses, >1% against 9 (33%), worst 4.55%, expiry close on cross side 16 (59%) | 35 crosses, >1% against 12 (34%), worst 3.22%, expiry close on cross side 20 (57%) |
| keep if Cross-day range % ≤ 1.54 | 27 crosses, >1% against 9 (33%), worst 4.55%, expiry close on cross side 17 (63%) | 47 crosses, >1% against 16 (34%), worst 3.22%, expiry close on cross side 28 (60%) |
| keep if Cross-day body % (cross side) ≤ 0.51 | 18 crosses, >1% against 6 (33%), worst 3.21%, expiry close on cross side 11 (61%) | 37 crosses, >1% against 13 (35%), worst 3.22%, expiry close on cross side 22 (59%) |

## Direction at expiry, by year (what an ATM credit spread needs)

| Year | Crosses | Expiry close on cross side | Average move at expiry (cross side) |
|---|---|---|---|
| 2016 | 5 | 3 (60%) | -0.36% |
| 2017 | 9 | 4 (44%) | +0.15% |
| 2018 | 8 | 5 (62%) | +0.20% |
| 2019 | 10 | 3 (30%) | -0.16% |
| 2020 | 6 | 5 (83%) | +2.24% |
| 2021 | 7 | 3 (43%) | -1.08% |
| 2022 | 12 | 7 (58%) | +0.40% |
| 2023 | 9 | 7 (78%) | +0.54% |
| 2024 | 11 | 5 (45%) | -0.06% |
| 2025 | 13 | 7 (54%) | -0.07% |
| 2026 | 12 | 6 (50%) | +0.18% |
| **All** | 102 | **55 (54%)** | +0.15% |

## Simple combinations (fixed by reasoning, not fitted), train vs test

| Rule | Train | Test |
|---|---|---|
| Up crosses only | 22 crosses, >1% against 6 (27%), worst 3.21%, expiry close on cross side 16 (73%) | 29 crosses, >1% against 8 (28%), worst 3.22%, expiry close on cross side 20 (69%) |
| Up cross, Nifty above its 200-day average | 17 crosses, >1% against 5 (29%), worst 3.21%, expiry close on cross side 11 (65%) | 20 crosses, >1% against 5 (25%), worst 3.22%, expiry close on cross side 15 (75%) |
| Up cross, expiry within 2 trading days | 11 crosses, >1% against 0 (0%), worst 0.81%, expiry close on cross side 9 (82%) | 10 crosses, >1% against 1 (10%), worst 1.50%, expiry close on cross side 8 (80%) |
| Up cross, VIX not higher than 5 days ago | 13 crosses, >1% against 2 (15%), worst 1.19%, expiry close on cross side 10 (77%) | 26 crosses, >1% against 7 (27%), worst 3.22%, expiry close on cross side 18 (69%) |
| Down cross, Nifty below its 200-day average | 5 crosses, >1% against 3 (60%), worst 4.55%, expiry close on cross side 1 (20%) | 9 crosses, >1% against 6 (67%), worst 2.42%, expiry close on cross side 2 (22%) |
