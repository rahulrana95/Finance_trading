# Intraday option-selling search: walk-forward results (harsh fills)

Slippage per leg per side: max(0.5 pt, 1.00% of price); costs x1.0.

Data: 2021-05-24 to 2026-07-02, 1234 days with a nearest weekly expiry. 130,815 combinations. 1 R = 1% of capital (max loss of one trade).

Out-of-sample = each year traded with the combo(s) chosen only from earlier years.

| Portfolio | Years | Trades | Total R (= % of capital) | Win rate | Worst day R | Max drawdown R |
|---|---|---|---|---|---|---|
| Top 1 each year | 2023: +0.1 / 2024: -0.3 / 2025: -0.7 / 2026: -0.5 | 94 | -1.4 | 77% | -1.06 | 2.2 |
| Top 10 each year, equal weight | 2023: +0.1 / 2024: -0.6 / 2025: -0.9 / 2026: +0.0 | 133 | -1.3 | 62% | -0.72 | 1.9 |

### Test year 2023 (chosen on data before 2023)

- Combos passing the consistency rule on training data: 706 of 130,815
- Share positive in 2023: all combos 6%, passing combos 29%

| # | Combo | Train trades | Train R | Train t | 2023 trades | 2023 R | 2023 worst | 2023 max DD |
|---|---|---|---|---|---|---|---|---|
| 1 | ema30 trend | d1.0% w200 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 67 | +1.1 | 6.5 | 21 | +0.1 | -0.00 | 0.0 |
| 2 | st30 trend | d1.0% w200 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 66 | +1.0 | 6.3 | 21 | +0.1 | -0.00 | 0.0 |
| 3 | prev_day trend | d1.0% w200 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 61 | +1.1 | 6.3 | 20 | +0.1 | -0.00 | 0.0 |
| 4 | ema30 trend | d1.0% w200 spread (put if up, call if down) | enter 10:00 | stop nonex credit | target 80% | expiry_day | 62 | +1.1 | 5.8 | 19 | +0.1 | -0.00 | 0.0 |
| 5 | prev_day trend | d1.0% w200 spread (put if up, call if down) | enter 09:30 | stop nonex credit | target none | expiry_day | 63 | +1.5 | 5.3 | 20 | +0.1 | -0.13 | 0.2 |
| 6 | ema1 trend | d1.0% w200 spread (put if up, call if down) | enter 10:00 | stop nonex credit | target 80% | expiry_day | 61 | +0.9 | 5.2 | 15 | +0.1 | -0.00 | 0.0 |
| 7 | ema30 trend | d1.0% w200 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 67 | +0.6 | 5.2 | 21 | +0.0 | -0.00 | 0.0 |
| 8 | prev_day trend | d1.0% w200 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 61 | +0.6 | 5.1 | 20 | +0.0 | -0.00 | 0.0 |
| 9 | prev_day trend | d1.0% w200 spread (put if up, call if down) | enter 09:30 | stop nonex credit | target 50% | expiry_day | 63 | +0.7 | 5.1 | 20 | +0.1 | -0.00 | 0.0 |
| 10 | prev_day trend | d1.0% w200 spread (put if up, call if down) | enter 09:30 | stop nonex credit | target 80% | expiry_day | 63 | +1.2 | 5.0 | 20 | +0.0 | -0.13 | 0.2 |

### Test year 2024 (chosen on data before 2024)

- Combos passing the consistency rule on training data: 167 of 130,815
- Share positive in 2024: all combos 7%, passing combos 22%

| # | Combo | Train trades | Train R | Train t | 2024 trades | 2024 R | 2024 worst | 2024 max DD |
|---|---|---|---|---|---|---|---|---|
| 1 | ema30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 73 | +1.7 | 7.1 | 44 | -0.3 | -1.03 | 1.0 |
| 2 | prev_day trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 67 | +1.7 | 7.1 | 43 | -1.1 | -1.03 | 1.6 |
| 3 | st30 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 71 | +1.6 | 6.9 | 43 | -0.2 | -1.03 | 1.0 |
| 4 | ema30 trend | d1.0% w200 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 88 | +1.2 | 6.8 | 48 | +0.1 | -0.74 | 0.7 |
| 5 | st30 trend | d1.0% w200 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 87 | +1.1 | 6.6 | 48 | +0.1 | -0.74 | 0.7 |
| 6 | prev_day trend | d1.0% w200 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 81 | +1.2 | 6.5 | 48 | -0.3 | -0.74 | 0.7 |
| 7 | ema30 trend | d1.0% w100 spread (put if up, call if down) | enter 10:00 | stop nonex credit | target 80% | expiry_day | 65 | +1.6 | 6.3 | 43 | -1.5 | -1.02 | 2.0 |
| 8 | ema5 trend | d0.5% w200 spread (put if up, call if down) | enter 14:00 | stop nonex credit | target 80% | expiry_day | 81 | +0.9 | 6.3 | 29 | -0.4 | -0.78 | 1.0 |
| 9 | ema5 trend | d0.5% w100 spread (put if up, call if down) | enter 14:00 | stop nonex credit | target 80% | expiry_day | 75 | +1.4 | 6.2 | 25 | -0.0 | -1.03 | 1.0 |
| 10 | prev_day trend | d1.0% w100 spread (put if up, call if down) | enter 10:00 | stop nonex credit | target 80% | expiry_day | 62 | +1.5 | 6.1 | 39 | -1.9 | -1.02 | 2.3 |

### Test year 2025 (chosen on data before 2025)

- Combos passing the consistency rule on training data: 29 of 130,815
- Share positive in 2025: all combos 9%, passing combos 31%

| # | Combo | Train trades | Train R | Train t | 2025 trades | 2025 R | 2025 worst | 2025 max DD |
|---|---|---|---|---|---|---|---|---|
| 1 | rsi15 trend | d1.0% w100 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 67 | +1.6 | 6.4 | 16 | -0.7 | -1.06 | 1.1 |
| 2 | rsi15 trend | d1.0% w200 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 83 | +1.2 | 6.4 | 19 | -0.7 | -1.03 | 1.0 |
| 3 | ema5 trend | d0.5% w100 spread (put if up, call if down) | enter 14:00 | stop nonex credit | target 50% | expiry_day | 100 | +1.4 | 5.4 | 17 | -1.1 | -0.90 | 1.3 |
| 4 | rsi30 trend | d0.5% w100 spread (put if up, call if down) | enter 14:00 | stop nonex credit | target 80% | expiry_day | 61 | +1.7 | 4.9 | 9 | -1.1 | -0.90 | 1.2 |
| 5 | ema5 trend | d0.5% w200 spread (put if up, call if down) | enter 14:00 | stop nonex credit | target 50% | expiry_day | 110 | +0.9 | 4.6 | 23 | -0.3 | -0.45 | 0.5 |
| 6 | rsi5 trend | d1.0% w200 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 80% | expiry_day | 82 | +1.0 | 4.3 | 23 | -0.7 | -1.03 | 1.0 |
| 7 | st1 trend | d0.5% w200 spread (put if up, call if down) | enter 14:00 | stop nonex credit | target none | expiry_day | 113 | +1.6 | 4.2 | 18 | +0.3 | -0.00 | 0.0 |
| 8 | rsi1 flat | IC d1.0% w200 | enter 10:00 | stop nonex credit | target none | expiry_day | 74 | +1.9 | 3.9 | 23 | -2.5 | -1.04 | 2.5 |
| 9 | ema30 trend | d1.0% w200 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 136 | +0.9 | 3.6 | 34 | -0.8 | -1.03 | 1.0 |
| 10 | st30 trend | d1.0% w200 spread (put if up, call if down) | enter 09:45 | stop nonex credit | target 50% | expiry_day | 135 | +0.9 | 3.5 | 34 | -0.8 | -1.03 | 1.0 |

### Test year 2026 (chosen on data before 2026)

- Combos passing the consistency rule on training data: 5 of 130,815
- Share positive in 2026: all combos 11%, passing combos 20%

| # | Combo | Train trades | Train R | Train t | 2026 trades | 2026 R | 2026 worst | 2026 max DD |
|---|---|---|---|---|---|---|---|---|
| 1 | st1 trend | d0.5% w200 spread (put if up, call if down) | enter 14:00 | stop nonex credit | target none | expiry_day | 131 | +1.9 | 4.8 | 13 | -0.5 | -0.64 | 0.7 |
| 2 | rsi1 trend | d0.0% w200 spread (put if up, call if down) | enter 14:00 | stop nonex credit | target 50% | expiry_day | 89 | +3.4 | 3.7 | 8 | -0.4 | -1.03 | 1.0 |
| 3 | rsi30 trend | d0.0% w200 spread (put if up, call if down) | enter 09:20 | stop 2.0x credit | target none | expiry_day | 119 | +8.1 | 2.3 | 8 | +1.8 | -0.79 | 0.8 |
| 4 | gap fade | d0.0% w200 spread (put if up, call if down) | enter 09:20 | stop 0.5x credit | target none | expiry_day | 94 | +4.6 | 1.9 | 13 | -0.6 | -0.33 | 1.4 |
| 5 | rsi15 flat | IC d0.5% w200 | enter 09:30 | stop 1.0x credit | target none | expiry_day | 99 | +3.6 | 1.6 | 4 | -0.1 | -0.20 | 0.3 |
