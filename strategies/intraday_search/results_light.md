# Intraday option-selling search: walk-forward results (light fills)

Slippage per leg per side: max(0.05 pt, 0.25% of price); costs x1.0.

Data: 2021-05-24 to 2026-07-02, 1234 days with a nearest weekly expiry. 130,815 combinations. 1 R = 1% of capital (max loss of one trade).

Out-of-sample = each year traded with the combo(s) chosen only from earlier years.

| Portfolio | Years | Trades | Total R (= % of capital) | Win rate | Worst day R | Max drawdown R |
|---|---|---|---|---|---|---|
| Top 1 each year | 2023: +0.5 / 2024: +0.6 / 2025: -0.4 / 2026: +0.5 | 125 | +1.1 | 97% | -1.01 | 1.3 |
| Top 10 each year, equal weight | 2023: +0.4 / 2024: +0.4 / 2025: -0.2 / 2026: +0.4 | 157 | +0.9 | 96% | -0.74 | 0.9 |

### Test year 2023 (chosen on data before 2023)

- Combos passing the consistency rule on training data: 3,748 of 130,815
- Share positive in 2023: all combos 28%, passing combos 57%

| # | Combo | Train trades | Train R | Train t | 2023 trades | 2023 R | 2023 worst | 2023 max DD |
|---|---|---|---|---|---|---|---|---|
| 1 | ema30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 71 | +2.7 | 10.4 | 26 | +0.5 | -0.01 | 0.0 |
| 2 | st30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 72 | +2.6 | 10.2 | 25 | +0.5 | -0.01 | 0.0 |
| 3 | ema30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 71 | +1.7 | 10.1 | 26 | +0.3 | -0.01 | 0.0 |
| 4 | st30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 72 | +1.6 | 9.9 | 25 | +0.3 | -0.01 | 0.0 |
| 5 | prev_day trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 70 | +2.6 | 9.8 | 25 | +0.5 | -0.01 | 0.0 |
| 6 | ema30 trend | d1.0% w100 spread (put if up, call if down) | enter 10:30 | stop nonex credit | target 80% | expiry_day | 67 | +2.1 | 9.5 | 18 | +0.3 | +0.01 | 0.0 |
| 7 | ema30 trend | d1.0% w200 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 75 | +1.7 | 9.3 | 33 | +0.3 | -0.00 | 0.0 |
| 8 | ema30 trend | d1.0% w100 spread (put if up, call if down) | enter 11:00 | stop nonex credit | target 50% | expiry_day | 65 | +1.1 | 9.3 | 17 | +0.1 | +0.00 | 0.0 |
| 9 | ema30 trend | d1.0% w100 spread (put if up, call if down) | enter 10:00 | stop nonex credit | target 80% | expiry_day | 67 | +2.5 | 9.3 | 27 | +0.5 | +0.01 | 0.0 |
| 10 | st30 trend | d1.0% w200 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 75 | +1.6 | 9.2 | 30 | +0.3 | -0.00 | 0.0 |

### Test year 2024 (chosen on data before 2024)

- Combos passing the consistency rule on training data: 1,863 of 130,815
- Share positive in 2024: all combos 25%, passing combos 41%

| # | Combo | Train trades | Train R | Train t | 2024 trades | 2024 R | 2024 worst | 2024 max DD |
|---|---|---|---|---|---|---|---|---|
| 1 | ema30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 97 | +3.2 | 11.3 | 49 | +0.6 | -1.01 | 1.0 |
| 2 | st30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 97 | +3.1 | 11.3 | 50 | +0.6 | -1.01 | 1.0 |
| 3 | ema30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 97 | +2.0 | 10.8 | 49 | +1.2 | +0.00 | 0.0 |
| 4 | st30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 97 | +1.9 | 10.8 | 50 | +1.3 | +0.00 | 0.0 |
| 5 | prev_day trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 95 | +3.1 | 10.7 | 50 | -0.0 | -1.01 | 1.0 |
| 6 | rsi30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:20 | stop nonex credit | target 80% | expiry_day | 62 | +1.8 | 10.4 | 22 | +0.0 | -1.01 | 1.0 |
| 7 | rsi30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:20 | stop nonex credit | target none | expiry_day | 62 | +2.2 | 10.4 | 22 | -0.8 | -1.01 | 1.6 |
| 8 | st30 trend | d1.0% w200 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 105 | +1.9 | 10.2 | 51 | +0.5 | -0.73 | 0.7 |
| 9 | ema30 trend | d1.0% w100 spread (put if up, call if down) | enter 10:30 | stop nonex credit | target 80% | expiry_day | 85 | +2.4 | 10.2 | 48 | -0.1 | -1.01 | 1.0 |
| 10 | ema30 trend | d1.0% w200 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 108 | +2.0 | 10.2 | 50 | +0.5 | -0.73 | 0.7 |

### Test year 2025 (chosen on data before 2025)

- Combos passing the consistency rule on training data: 543 of 130,815
- Share positive in 2025: all combos 34%, passing combos 60%

| # | Combo | Train trades | Train R | Train t | 2025 trades | 2025 R | 2025 worst | 2025 max DD |
|---|---|---|---|---|---|---|---|---|
| 1 | ema30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 146 | +3.2 | 12.2 | 42 | -0.4 | -1.01 | 1.0 |
| 2 | st30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 147 | +3.2 | 12.1 | 42 | -0.4 | -1.01 | 1.0 |
| 3 | rsi30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:20 | stop nonex credit | target 50% | expiry_day | 84 | +1.8 | 11.2 | 17 | +0.3 | +0.00 | 0.0 |
| 4 | ema30 trend | d1.0% w200 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 158 | +2.1 | 10.6 | 48 | -0.5 | -1.01 | 1.0 |
| 5 | st30 trend | d1.0% w200 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 156 | +2.1 | 10.5 | 47 | -0.5 | -1.01 | 1.0 |
| 6 | rsi30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:30 | stop nonex credit | target 50% | expiry_day | 83 | +1.7 | 10.4 | 17 | +0.3 | +0.00 | 0.0 |
| 7 | rsi15 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 89 | +2.9 | 10.3 | 24 | -0.4 | -1.01 | 1.0 |
| 8 | rsi30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 90 | +1.8 | 9.9 | 24 | +0.4 | +0.00 | 0.0 |
| 9 | rsi15 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 89 | +1.8 | 9.7 | 24 | -0.6 | -1.01 | 1.0 |
| 10 | rsi30 trend | d1.0% w200 spread (put if up, call if down) | enter 09:20 | stop nonex credit | target 50% | expiry_day | 89 | +1.1 | 9.5 | 21 | +0.2 | +0.00 | 0.0 |

### Test year 2026 (chosen on data before 2026)

- Combos passing the consistency rule on training data: 204 of 130,815
- Share positive in 2026: all combos 24%, passing combos 68%

| # | Combo | Train trades | Train R | Train t | 2026 trades | 2026 R | 2026 worst | 2026 max DD |
|---|---|---|---|---|---|---|---|---|
| 1 | rsi30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:20 | stop nonex credit | target 50% | expiry_day | 101 | +2.1 | 11.3 | 8 | +0.5 | +0.00 | 0.0 |
| 2 | rsi30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 114 | +2.2 | 10.5 | 10 | +0.4 | +0.00 | 0.0 |
| 3 | rsi30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:30 | stop nonex credit | target 50% | expiry_day | 100 | +2.0 | 10.4 | 7 | +0.4 | +0.03 | 0.0 |
| 4 | ema30 trend | d1.0% w100 spread (put if up, call if down) | enter 11:00 | stop nonex credit | target 50% | expiry_day | 155 | +2.4 | 10.1 | 16 | +0.3 | -0.00 | 0.0 |
| 5 | rsi30 trend | d1.0% w100 spread (put if up, call if down) | enter 11:00 | stop nonex credit | target 50% | expiry_day | 85 | +1.2 | 9.7 | 11 | +0.2 | +0.00 | 0.0 |
| 6 | rsi15 trend | d1.0% w100 spread (put if up, call if down) | enter 10:30 | stop nonex credit | target 80% | expiry_day | 94 | +2.3 | 9.7 | 15 | +0.5 | +0.01 | 0.0 |
| 7 | rsi30 trend | d1.0% w200 spread (put if up, call if down) | enter 09:20 | stop nonex credit | target 50% | expiry_day | 110 | +1.4 | 9.5 | 8 | +0.3 | +0.00 | 0.0 |
| 8 | ema15 trend | d1.0% w200 spread (put if up, call if down) | enter 11:00 | stop nonex credit | target 50% | expiry_day | 185 | +1.5 | 9.3 | 18 | +0.2 | +0.00 | 0.0 |
| 9 | rsi15 trend | d1.0% w100 spread (put if up, call if down) | enter 09:20 | stop nonex credit | target 50% | expiry_day | 99 | +2.3 | 9.3 | 12 | +0.6 | +0.00 | 0.0 |
| 10 | ema30 trend | d1.0% w200 spread (put if up, call if down) | enter 11:00 | stop nonex credit | target 50% | expiry_day | 182 | +1.5 | 9.2 | 18 | +0.2 | +0.00 | 0.0 |
