# Intraday option-selling search: walk-forward results (frictionless fills)

Slippage per leg per side: max(0.0 pt, 0.00% of price); costs x0.0.

Data: 2021-05-24 to 2026-07-02, 1234 days with a nearest weekly expiry. 130,815 combinations. 1 R = 1% of capital (max loss of one trade).

Out-of-sample = each year traded with the combo(s) chosen only from earlier years.

| Portfolio | Years | Trades | Total R (= % of capital) | Win rate | Worst day R | Max drawdown R |
|---|---|---|---|---|---|---|
| Top 1 each year | 2023: +0.4 / 2024: +1.4 / 2025: -0.2 / 2026: +0.5 | 131 | +2.2 | 98% | -0.99 | 1.0 |
| Top 10 each year, equal weight | 2023: +0.4 / 2024: +0.7 / 2025: +0.1 / 2026: +0.4 | 158 | +1.4 | 96% | -0.49 | 0.5 |

### Test year 2023 (chosen on data before 2023)

- Combos passing the consistency rule on training data: 10,729 of 130,815
- Share positive in 2023: all combos 46%, passing combos 48%

| # | Combo | Train trades | Train R | Train t | 2023 trades | 2023 R | 2023 worst | 2023 max DD |
|---|---|---|---|---|---|---|---|---|
| 1 | ema30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 72 | +2.0 | 11.4 | 28 | +0.4 | -0.01 | 0.0 |
| 2 | ema30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 72 | +3.0 | 11.4 | 28 | +0.6 | -0.01 | 0.0 |
| 3 | st30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 73 | +1.9 | 11.3 | 26 | +0.4 | -0.01 | 0.0 |
| 4 | st30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 73 | +2.9 | 11.2 | 26 | +0.6 | -0.01 | 0.0 |
| 5 | ema30 trend | d1.0% w100 spread (put if up, call if down) | enter 11:00 | stop nonex credit | target 50% | expiry_day | 67 | +1.4 | 11.1 | 19 | +0.2 | +0.01 | 0.0 |
| 6 | ema30 trend | d1.0% w200 spread (put if up, call if down) | enter 11:00 | stop nonex credit | target 50% | expiry_day | 75 | +0.9 | 10.9 | 26 | +0.2 | +0.00 | 0.0 |
| 7 | prev_day trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 71 | +2.9 | 10.7 | 27 | +0.6 | -0.01 | 0.0 |
| 8 | ema15 trend | d1.0% w100 spread (put if up, call if down) | enter 11:00 | stop nonex credit | target 50% | expiry_day | 65 | +1.3 | 10.5 | 20 | +0.2 | +0.01 | 0.0 |
| 9 | ema30 trend | d1.0% w100 spread (put if up, call if down) | enter 10:30 | stop nonex credit | target 80% | expiry_day | 70 | +2.4 | 10.5 | 22 | +0.4 | +0.01 | 0.0 |
| 10 | ema30 trend | d1.0% w200 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 79 | +1.3 | 10.4 | 35 | +0.3 | -0.00 | 0.0 |

### Test year 2024 (chosen on data before 2024)

- Combos passing the consistency rule on training data: 4,791 of 130,815
- Share positive in 2024: all combos 49%, passing combos 55%

| # | Combo | Train trades | Train R | Train t | 2024 trades | 2024 R | 2024 worst | 2024 max DD |
|---|---|---|---|---|---|---|---|---|
| 1 | st30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 99 | +2.3 | 12.6 | 50 | +1.4 | +0.01 | 0.0 |
| 2 | st30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 99 | +3.5 | 12.5 | 50 | +0.8 | -1.00 | 1.0 |
| 3 | ema30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 100 | +3.6 | 12.5 | 49 | +0.8 | -1.00 | 1.0 |
| 4 | ema30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 100 | +2.3 | 12.5 | 49 | +1.4 | +0.01 | 0.0 |
| 5 | ema15 trend | d1.0% w200 spread (put if up, call if down) | enter 13:00 | stop nonex credit | target 50% | expiry_day | 71 | +0.5 | 12.4 | 28 | -0.6 | -0.60 | 0.9 |
| 6 | ema30 trend | d1.0% w100 spread (put if up, call if down) | enter 11:00 | stop nonex credit | target 50% | expiry_day | 86 | +1.6 | 12.0 | 46 | +0.9 | +0.01 | 0.0 |
| 7 | rsi30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:20 | stop nonex credit | target 50% | expiry_day | 63 | +1.3 | 11.9 | 22 | +0.8 | +0.01 | 0.0 |
| 8 | ema30 trend | d1.0% w200 spread (put if up, call if down) | enter 11:00 | stop nonex credit | target 50% | expiry_day | 101 | +1.0 | 11.9 | 50 | +0.7 | +0.00 | 0.0 |
| 9 | rsi30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:20 | stop nonex credit | target 80% | expiry_day | 63 | +2.0 | 11.8 | 22 | +0.1 | -1.00 | 1.0 |
| 10 | prev_day trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 98 | +3.5 | 11.8 | 50 | +0.2 | -1.00 | 1.0 |

### Test year 2025 (chosen on data before 2025)

- Combos passing the consistency rule on training data: 1,775 of 130,815
- Share positive in 2025: all combos 59%, passing combos 74%

| # | Combo | Train trades | Train R | Train t | 2025 trades | 2025 R | 2025 worst | 2025 max DD |
|---|---|---|---|---|---|---|---|---|
| 1 | ema30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 149 | +3.8 | 14.0 | 45 | -0.2 | -0.99 | 1.0 |
| 2 | st30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 149 | +3.7 | 13.9 | 45 | -0.2 | -0.99 | 1.0 |
| 3 | rsi30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:20 | stop nonex credit | target 50% | expiry_day | 85 | +2.1 | 12.9 | 19 | +0.4 | +0.01 | 0.0 |
| 4 | ema30 trend | d1.0% w200 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 164 | +2.6 | 12.6 | 48 | -0.4 | -1.00 | 1.0 |
| 5 | st30 trend | d1.0% w200 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 163 | +2.5 | 12.5 | 47 | -0.4 | -1.00 | 1.0 |
| 6 | rsi30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:30 | stop nonex credit | target 50% | expiry_day | 85 | +2.0 | 12.0 | 19 | +0.4 | +0.01 | 0.0 |
| 7 | ema30 trend | d1.0% w100 spread (put if up, call if down) | enter 11:00 | stop nonex credit | target 50% | expiry_day | 132 | +2.5 | 11.5 | 29 | +0.5 | +0.01 | 0.0 |
| 8 | rsi30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 93 | +2.1 | 11.5 | 26 | +0.5 | +0.01 | 0.0 |
| 9 | rsi15 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 91 | +3.3 | 11.4 | 25 | -0.2 | -0.99 | 1.0 |
| 10 | rsi30 trend | d1.0% w200 spread (put if up, call if down) | enter 09:30 | stop nonex credit | target 50% | expiry_day | 88 | +1.3 | 11.3 | 19 | +0.3 | +0.00 | 0.0 |

### Test year 2026 (chosen on data before 2026)

- Combos passing the consistency rule on training data: 932 of 130,815
- Share positive in 2026: all combos 38%, passing combos 72%

| # | Combo | Train trades | Train R | Train t | 2026 trades | 2026 R | 2026 worst | 2026 max DD |
|---|---|---|---|---|---|---|---|---|
| 1 | rsi30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:20 | stop nonex credit | target 50% | expiry_day | 104 | +2.5 | 13.1 | 8 | +0.5 | +0.01 | 0.0 |
| 2 | ema15 trend | d1.0% w200 spread (put if up, call if down) | enter 11:00 | stop nonex credit | target 50% | expiry_day | 192 | +2.0 | 12.5 | 19 | +0.3 | +0.00 | 0.0 |
| 3 | ema30 trend | d1.0% w100 spread (put if up, call if down) | enter 11:00 | stop nonex credit | target 50% | expiry_day | 161 | +3.0 | 12.4 | 17 | +0.4 | +0.00 | 0.0 |
| 4 | rsi30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 119 | +2.6 | 12.2 | 10 | +0.4 | +0.01 | 0.0 |
| 5 | ema30 trend | d1.0% w200 spread (put if up, call if down) | enter 11:00 | stop nonex credit | target 50% | expiry_day | 192 | +2.1 | 12.2 | 19 | +0.3 | +0.00 | 0.0 |
| 6 | prev_day trend | d1.0% w200 spread (put if up, call if down) | enter 11:00 | stop nonex credit | target 50% | expiry_day | 181 | +2.0 | 12.1 | 18 | +0.3 | +0.00 | 0.0 |
| 7 | rsi30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:30 | stop nonex credit | target 50% | expiry_day | 104 | +2.4 | 12.1 | 8 | +0.4 | +0.01 | 0.0 |
| 8 | rsi30 trend | d1.0% w100 spread (put if up, call if down) | enter 11:00 | stop nonex credit | target 50% | expiry_day | 88 | +1.5 | 12.0 | 11 | +0.3 | +0.01 | 0.0 |
| 9 | rsi30 trend | d1.0% w200 spread (put if up, call if down) | enter 11:00 | stop nonex credit | target 50% | expiry_day | 105 | +1.1 | 11.4 | 12 | +0.2 | +0.00 | 0.0 |
| 10 | rsi15 trend | d1.0% w100 spread (put if up, call if down) | enter 10:30 | stop nonex credit | target 80% | expiry_day | 101 | +2.7 | 11.2 | 15 | +0.6 | +0.01 | 0.0 |
