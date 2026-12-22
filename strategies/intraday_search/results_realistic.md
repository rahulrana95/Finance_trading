# Intraday option-selling search: walk-forward results (realistic fills)

Slippage per leg per side: max(0.1 pt, 0.50% of price); costs x1.0.

Data: 2021-05-24 to 2026-07-02, 1234 days with a nearest weekly expiry. 130,815 combinations. 1 R = 1% of capital (max loss of one trade).

Out-of-sample = each year traded with the combo(s) chosen only from earlier years.

| Portfolio | Years | Trades | Total R (= % of capital) | Win rate | Worst day R | Max drawdown R |
|---|---|---|---|---|---|---|
| Top 1 each year | 2023: +0.4 / 2024: +0.5 / 2025: -0.5 / 2026: +0.4 | 121 | +0.9 | 97% | -1.03 | 1.4 |
| Top 10 each year, equal weight | 2023: +0.3 / 2024: +0.4 / 2025: -0.3 / 2026: +0.4 | 151 | +0.8 | 96% | -0.75 | 0.9 |

### Test year 2023 (chosen on data before 2023)

- Combos passing the consistency rule on training data: 2,814 of 130,815
- Share positive in 2023: all combos 22%, passing combos 58%

| # | Combo | Train trades | Train R | Train t | 2023 trades | 2023 R | 2023 worst | 2023 max DD |
|---|---|---|---|---|---|---|---|---|
| 1 | ema30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 70 | +2.5 | 10.0 | 25 | +0.4 | -0.01 | 0.0 |
| 2 | st30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 72 | +2.4 | 9.7 | 25 | +0.4 | -0.01 | 0.0 |
| 3 | ema30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 70 | +1.6 | 9.6 | 25 | +0.2 | -0.01 | 0.0 |
| 4 | prev_day trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 68 | +2.5 | 9.5 | 24 | +0.4 | -0.01 | 0.0 |
| 5 | st30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 72 | +1.5 | 9.3 | 25 | +0.2 | -0.01 | 0.0 |
| 6 | ema30 trend | d1.0% w200 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 73 | +1.6 | 9.1 | 32 | +0.3 | -0.01 | 0.0 |
| 7 | ema30 trend | d1.0% w100 spread (put if up, call if down) | enter 10:30 | stop nonex credit | target 80% | expiry_day | 66 | +2.0 | 9.0 | 18 | +0.3 | +0.00 | 0.0 |
| 8 | st30 trend | d1.0% w200 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 74 | +1.6 | 8.9 | 30 | +0.3 | -0.01 | 0.0 |
| 9 | ema30 trend | d1.0% w100 spread (put if up, call if down) | enter 10:00 | stop nonex credit | target 80% | expiry_day | 66 | +2.4 | 8.8 | 26 | +0.4 | +0.00 | 0.0 |
| 10 | prev_day trend | d1.0% w100 spread (put if up, call if down) | enter 10:00 | stop nonex credit | target 80% | expiry_day | 61 | +2.2 | 8.7 | 25 | +0.4 | +0.00 | 0.0 |

### Test year 2024 (chosen on data before 2024)

- Combos passing the consistency rule on training data: 1,345 of 130,815
- Share positive in 2024: all combos 17%, passing combos 38%

| # | Combo | Train trades | Train R | Train t | 2024 trades | 2024 R | 2024 worst | 2024 max DD |
|---|---|---|---|---|---|---|---|---|
| 1 | ema30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 95 | +3.0 | 10.8 | 49 | +0.5 | -1.02 | 1.0 |
| 2 | st30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 97 | +2.9 | 10.6 | 50 | +0.5 | -1.02 | 1.0 |
| 3 | prev_day trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 92 | +2.9 | 10.2 | 49 | -0.1 | -1.02 | 1.0 |
| 4 | ema30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 95 | +1.8 | 10.1 | 49 | +1.2 | +0.00 | 0.0 |
| 5 | st30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 97 | +1.7 | 10.0 | 50 | +1.2 | +0.00 | 0.0 |
| 6 | ema30 trend | d1.0% w200 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 105 | +1.9 | 9.8 | 50 | +0.4 | -0.73 | 0.7 |
| 7 | st30 trend | d1.0% w200 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 104 | +1.8 | 9.8 | 51 | +0.4 | -0.73 | 0.7 |
| 8 | ema30 trend | d1.0% w100 spread (put if up, call if down) | enter 10:30 | stop nonex credit | target 80% | expiry_day | 84 | +2.2 | 9.6 | 46 | -0.2 | -1.01 | 1.0 |
| 9 | ema30 trend | d1.0% w100 spread (put if up, call if down) | enter 10:00 | stop nonex credit | target 80% | expiry_day | 92 | +2.8 | 9.6 | 48 | +0.2 | -1.01 | 1.0 |
| 10 | prev_day trend | d1.0% w100 spread (put if up, call if down) | enter 10:00 | stop nonex credit | target 80% | expiry_day | 86 | +2.6 | 9.3 | 47 | -0.2 | -1.01 | 1.0 |

### Test year 2025 (chosen on data before 2025)

- Combos passing the consistency rule on training data: 338 of 130,815
- Share positive in 2025: all combos 24%, passing combos 57%

| # | Combo | Train trades | Train R | Train t | 2025 trades | 2025 R | 2025 worst | 2025 max DD |
|---|---|---|---|---|---|---|---|---|
| 1 | ema30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 144 | +3.0 | 11.6 | 39 | -0.5 | -1.03 | 1.0 |
| 2 | st30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 147 | +2.9 | 11.4 | 39 | -0.5 | -1.03 | 1.0 |
| 3 | rsi30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:20 | stop nonex credit | target 50% | expiry_day | 81 | +1.6 | 10.6 | 16 | +0.3 | +0.00 | 0.0 |
| 4 | ema30 trend | d1.0% w200 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 155 | +2.0 | 10.1 | 46 | -0.6 | -1.01 | 1.0 |
| 5 | st30 trend | d1.0% w200 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 155 | +1.9 | 9.9 | 45 | -0.6 | -1.01 | 1.0 |
| 6 | rsi30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:30 | stop nonex credit | target 50% | expiry_day | 81 | +1.6 | 9.8 | 15 | +0.3 | +0.00 | 0.0 |
| 7 | rsi15 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 88 | +2.7 | 9.8 | 22 | -0.4 | -1.03 | 1.0 |
| 8 | rsi30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 90 | +1.6 | 9.2 | 23 | +0.4 | +0.00 | 0.0 |
| 9 | rsi15 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 88 | +1.7 | 9.1 | 22 | -0.7 | -1.03 | 1.0 |
| 10 | rsi15 trend | d1.0% w200 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 96 | +1.9 | 9.0 | 25 | -0.6 | -1.01 | 1.0 |

### Test year 2026 (chosen on data before 2026)

- Combos passing the consistency rule on training data: 139 of 130,815
- Share positive in 2026: all combos 19%, passing combos 64%

| # | Combo | Train trades | Train R | Train t | 2026 trades | 2026 R | 2026 worst | 2026 max DD |
|---|---|---|---|---|---|---|---|---|
| 1 | rsi30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:20 | stop nonex credit | target 50% | expiry_day | 97 | +1.9 | 10.6 | 8 | +0.4 | +0.00 | 0.0 |
| 2 | rsi30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:30 | stop nonex credit | target 50% | expiry_day | 96 | +1.8 | 9.8 | 7 | +0.4 | +0.03 | 0.0 |
| 3 | rsi30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 113 | +2.0 | 9.8 | 10 | +0.4 | +0.00 | 0.0 |
| 4 | ema30 trend | d1.0% w100 spread (put if up, call if down) | enter 11:00 | stop nonex credit | target 50% | expiry_day | 147 | +2.1 | 9.2 | 16 | +0.3 | -0.01 | 0.0 |
| 5 | rsi15 trend | d1.0% w100 spread (put if up, call if down) | enter 10:30 | stop nonex credit | target 80% | expiry_day | 92 | +2.1 | 9.0 | 15 | +0.5 | +0.00 | 0.0 |
| 6 | rsi30 trend | d1.0% w200 spread (put if up, call if down) | enter 09:20 | stop nonex credit | target 50% | expiry_day | 107 | +1.3 | 9.0 | 8 | +0.3 | +0.00 | 0.0 |
| 7 | rsi15 trend | d1.0% w100 spread (put if up, call if down) | enter 09:20 | stop nonex credit | target 50% | expiry_day | 95 | +2.1 | 8.8 | 12 | +0.6 | +0.00 | 0.0 |
| 8 | rsi30 trend | d1.0% w100 spread (put if up, call if down) | enter 11:00 | stop nonex credit | target 50% | expiry_day | 81 | +1.1 | 8.8 | 11 | +0.2 | +0.00 | 0.0 |
| 9 | ema15 trend | d1.0% w200 spread (put if up, call if down) | enter 11:00 | stop nonex credit | target 50% | expiry_day | 170 | +1.4 | 8.6 | 18 | +0.2 | -0.00 | 0.0 |
| 10 | rsi15 trend | d1.0% w200 spread (put if up, call if down) | enter 10:30 | stop nonex credit | target 80% | expiry_day | 109 | +1.5 | 8.6 | 16 | +0.3 | +0.00 | 0.0 |
