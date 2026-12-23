data to 2026-12-23, 499 stocks

## Patterns
| pattern                 | period        |   events |   win% |   avg_trade% |     t |   r20% |   vs_nifty20% |   vs_nifty60% |
|:------------------------|:--------------|---------:|-------:|-------------:|------:|-------:|--------------:|--------------:|
| squeeze_breakout        | train 2013-20 |     2084 |  45.39 |         0.69 |  0.75 |   2.29 |          1.19 |          3.53 |
| rsi2_oversold_uptrend   | train 2013-20 |    32432 |  47.12 |         0.47 |  3.30 |   2.05 |          1.37 |          3.92 |
| three_down_days_uptrend | train 2013-20 |    35030 |  46.10 |         0.41 |  2.40 |   2.08 |          1.30 |          4.10 |
| nr7_breakout            | train 2013-20 |    27219 |  43.97 |         0.41 |  0.80 |   1.99 |          0.76 |          4.84 |
| new_52w_high            | train 2013-20 |     3303 |  43.93 |         0.32 | -1.02 |   2.19 |          1.13 |          4.69 |
| pullback_to_ema20       | train 2013-20 |    48593 |  44.57 |         0.28 |  0.88 |   1.69 |          0.88 |          3.50 |
| macd_cross_above_zero   | train 2013-20 |    11144 |  42.90 |         0.19 | -0.43 |   1.63 |          0.83 |          3.09 |
| random_day_BASELINE     | train 2013-20 |    12841 |  43.63 |         0.18 |  0.94 |   1.46 |          0.45 |          2.55 |
| golden_cross            | train 2013-20 |     1798 |  42.32 |         0.08 | -0.95 |   2.07 |          1.02 |          3.47 |
| support_bounce          | train 2013-20 |    10459 |  42.95 |        -0.08 |  2.83 |   0.92 |          0.24 |          1.16 |
| ema20_50_cross          | train 2013-20 |     4334 |  41.39 |        -0.08 | -1.77 |   0.99 |         -0.11 |          2.09 |
| support_break_AVOID     | train 2013-20 |     9197 |  41.12 |        -0.22 |  2.95 |   0.51 |          0.39 |          1.62 |
| breakout_20d_volume     | train 2013-20 |    20263 |  39.44 |        -0.25 | -3.67 |   1.48 |          0.39 |          4.30 |
| gap_up_volume           | train 2013-20 |     1268 |  35.88 |        -0.93 | -4.70 |   0.42 |         -0.92 |          3.18 |
| rsi2_oversold_uptrend   | test 2021-26  |    38972 |  46.59 |         0.45 |  3.08 |   1.97 |          1.16 |          4.24 |
| support_break_AVOID     | test 2021-26  |     9182 |  45.91 |         0.43 |  4.15 |   2.04 |          1.07 |          3.49 |
| three_down_days_uptrend | test 2021-26  |    40777 |  46.02 |         0.40 |  2.24 |   2.09 |          1.31 |          4.34 |
| gap_up_volume           | test 2021-26  |     1208 |  43.79 |         0.37 | -0.75 |   2.75 |          1.85 |          6.41 |
| pullback_to_ema20       | test 2021-26  |    51584 |  44.08 |         0.30 |  1.46 |   1.96 |          1.36 |          4.76 |
| macd_cross_above_zero   | test 2021-26  |    11541 |  42.60 |         0.22 |  0.36 |   2.32 |          1.63 |          4.98 |
| new_52w_high            | test 2021-26  |     3785 |  42.91 |         0.22 | -0.83 |   2.38 |          1.68 |          5.62 |
| ema20_50_cross          | test 2021-26  |     4337 |  43.14 |         0.21 | -0.49 |   1.85 |          1.35 |          4.70 |
| golden_cross            | test 2021-26  |     1535 |  43.26 |         0.13 | -0.70 |   1.61 |          1.39 |          3.80 |
| random_day_BASELINE     | test 2021-26  |    12543 |  43.57 |         0.12 |  0.76 |   1.57 |          0.95 |          3.77 |
| nr7_breakout            | test 2021-26  |    27524 |  43.42 |         0.11 | -0.37 |   1.87 |          1.21 |          3.94 |
| support_bounce          | test 2021-26  |    11249 |  43.15 |         0.07 |  3.08 |   0.97 |          0.42 |          2.20 |
| breakout_20d_volume     | test 2021-26  |    22042 |  40.08 |        -0.09 | -2.79 |   2.16 |          1.42 |          5.06 |
| squeeze_breakout        | test 2021-26  |     2155 |  39.77 |        -0.15 | -1.06 |   1.37 |          0.91 |          2.59 |

## Per-stock persistence
{
 "pairs": 2608.0,
 "spearman_train_vs_test": 0.037,
 "best_pick_train%": 1.687,
 "best_pick_test%": 0.212,
 "same_pattern_all_stocks_test%": 0.228,
 "best_pick_test_positive_share%": 57.105
}

## Stock+pattern pairs good in both halves (top 40)
| symbol     | pattern                 |   mean_train |   count_train |   mean_test |   count_test |
|:-----------|:------------------------|-------------:|--------------:|------------:|-------------:|
| UNOMINDA   | support_bounce          |         1.42 |            23 |        7.42 |        21.00 |
| TATAELXSI  | new_52w_high            |         1.17 |            15 |        6.18 |         8.00 |
| GALLANTT   | support_bounce          |         1.15 |            17 |        4.95 |        11.00 |
| EIHOTEL    | support_bounce          |         1.65 |            43 |        4.48 |        15.00 |
| M&MFIN     | support_bounce          |         1.73 |            28 |        4.37 |        18.00 |
| HSCL       | support_bounce          |         1.17 |            24 |        4.04 |        12.00 |
| KIRLOSENG  | pullback_to_ema20       |         1.37 |           185 |        3.98 |       139.00 |
| GMDCLTD    | macd_cross_above_zero   |         1.68 |            18 |        3.79 |        23.00 |
| NATIONALUM | rsi2_oversold_uptrend   |         2.59 |            63 |        3.78 |        84.00 |
| ADANIPOWER | nr7_breakout            |         1.22 |            78 |        3.73 |        62.00 |
| HBLENGINE  | support_bounce          |         2.63 |            25 |        3.55 |        16.00 |
| NEULANDLAB | macd_cross_above_zero   |         1.22 |            32 |        3.46 |        31.00 |
| NCC        | three_down_days_uptrend |         2.05 |           101 |        3.45 |        58.00 |
| THANGAMAYL | support_bounce          |         1.19 |            31 |        3.13 |         8.00 |
| NATIONALUM | three_down_days_uptrend |         2.09 |            64 |        3.11 |        87.00 |
| OLECTRA    | support_bounce          |         3.96 |            21 |        3.06 |        24.00 |
| MMTC       | macd_cross_above_zero   |         3.79 |            23 |        2.98 |        18.00 |
| BRIGADE    | three_down_days_uptrend |         1.56 |           106 |        2.98 |        84.00 |
| THANGAMAYL | rsi2_oversold_uptrend   |         1.28 |            89 |        2.85 |        91.00 |
| TIINDIA    | macd_cross_above_zero   |         1.54 |            22 |        2.84 |        22.00 |
| JPPOWER    | macd_cross_above_zero   |         4.96 |            16 |        2.83 |        16.00 |
| GVT&D      | rsi2_oversold_uptrend   |         2.49 |            65 |        2.82 |       115.00 |
| BRIGADE    | rsi2_oversold_uptrend   |         1.56 |            82 |        2.78 |        92.00 |
| SARDAEN    | macd_cross_above_zero   |         2.68 |            24 |        2.55 |        30.00 |
| HBLENGINE  | pullback_to_ema20       |         2.55 |           118 |        2.53 |       135.00 |
| NCC        | rsi2_oversold_uptrend   |         1.10 |            97 |        2.53 |        65.00 |
| DIXON      | pullback_to_ema20       |         1.26 |            34 |        2.52 |        91.00 |
| RKFORGE    | breakout_20d_volume     |         2.16 |            65 |        2.50 |        63.00 |
| PGEL       | macd_cross_above_zero   |         2.06 |            28 |        2.48 |        31.00 |
| TITAGARH   | macd_cross_above_zero   |         2.01 |            20 |        2.44 |        25.00 |
| SHRIRAMFIN | support_bounce          |         2.50 |            19 |        2.41 |        13.00 |
| RADICO     | support_bounce          |         2.68 |            24 |        2.26 |        15.00 |
| DIXON      | three_down_days_uptrend |         4.27 |            29 |        2.25 |        83.00 |
| CEATLTD    | breakout_20d_volume     |         3.61 |            83 |        2.24 |        61.00 |
| IIFL       | rsi2_oversold_uptrend   |         1.04 |           118 |        2.20 |       100.00 |
| KPITTECH   | three_down_days_uptrend |         2.74 |            15 |        2.19 |        92.00 |
| DIXON      | macd_cross_above_zero   |         4.03 |            17 |        2.18 |        32.00 |
| GVT&D      | pullback_to_ema20       |         2.16 |           104 |        2.14 |       168.00 |
| ADANIENT   | support_bounce          |         1.17 |            26 |        2.14 |        20.00 |
| DIXON      | rsi2_oversold_uptrend   |         3.55 |            25 |        2.09 |        93.00 |

## Top 3 per sector (3 years to today)
| sector                            | symbol     |   cagr% |   pos_12m% |   maxdd% |   sharpe |   score |
|:----------------------------------|:-----------|--------:|-----------:|---------:|---------:|--------:|
| Automobile and Auto Components    | EICHERMOT  |   29.60 |      99.59 |   -19.58 |     1.15 |    0.95 |
| Automobile and Auto Components    | TVSMOTOR   |   29.91 |      99.59 |   -26.21 |     1.09 |    0.91 |
| Automobile and Auto Components    | SHRIPISTON |   51.88 |      95.27 |   -28.27 |     1.24 |    0.90 |
| Capital Goods                     | WELCORP    |   64.64 |      93.83 |   -25.49 |     1.39 |    0.96 |
| Capital Goods                     | TDPOWERSYS |   70.25 |     100.00 |   -35.62 |     1.29 |    0.94 |
| Capital Goods                     | GVT&D      |  109.98 |     100.00 |   -39.90 |     1.88 |    0.93 |
| Chemicals                         | PRIVISCL   |   51.80 |     100.00 |   -28.29 |     1.31 |    0.96 |
| Chemicals                         | NAVINFLUOR |   47.76 |      98.15 |   -24.40 |     1.33 |    0.96 |
| Chemicals                         | SOLARINDS  |   43.66 |      99.79 |   -33.07 |     1.16 |    0.90 |
| Construction                      | CEMPRO     |   73.58 |      97.94 |   -45.32 |     1.34 |    0.94 |
| Construction                      | KPIL       |   28.96 |      62.55 |   -40.28 |     0.89 |    0.89 |
| Construction                      | LT         |    8.22 |      74.69 |   -24.35 |     0.44 |    0.86 |
| Construction Materials            | GRASIM     |   15.34 |      97.12 |   -19.23 |     0.73 |    1.00 |
| Construction Materials            | ULTRACEMCO |    7.12 |      75.72 |   -20.61 |     0.41 |    0.83 |
| Construction Materials            | JKCEMENT   |   10.31 |      70.37 |   -37.64 |     0.48 |    0.77 |
| Consumer Durables                 | AMBER      |   28.87 |      74.90 |   -35.38 |     0.78 |    0.89 |
| Consumer Durables                 | TITAN      |   10.38 |      75.93 |   -22.50 |     0.54 |    0.84 |
| Consumer Durables                 | THANGAMAYL |   33.12 |      93.21 |   -53.60 |     0.81 |    0.80 |
| Consumer Services                 | NYKAA      |   30.64 |      96.50 |   -29.97 |     1.03 |    0.95 |
| Consumer Services                 | ETERNAL    |   49.80 |      89.92 |   -39.13 |     1.28 |    0.90 |
| Consumer Services                 | INDHOTEL   |   27.64 |      54.73 |   -35.63 |     0.97 |    0.83 |
| Diversified                       | GODREJIND  |   14.71 |      58.85 |   -44.91 |     0.53 |    1.00 |
| Fast Moving Consumer Goods        | MARICO     |   23.79 |     100.00 |   -16.66 |     1.05 |    0.97 |
| Fast Moving Consumer Goods        | RADICO     |   39.75 |     100.00 |   -27.44 |     1.19 |    0.94 |
| Fast Moving Consumer Goods        | LTFOODS    |   27.87 |      70.78 |   -33.47 |     0.79 |    0.80 |
| Financial Services                | FEDERALBNK |   31.47 |      95.47 |   -18.07 |     1.18 |    0.95 |
| Financial Services                | KARURVYSYA |   32.99 |     100.00 |   -23.09 |     1.00 |    0.95 |
| Financial Services                | INDIANB    |   32.55 |      96.30 |   -21.85 |     1.01 |    0.95 |
| Healthcare                        | LAURUSLABS |   90.46 |     100.00 |   -18.69 |     2.09 |    0.97 |
| Healthcare                        | TORNTPHARM |   32.92 |      99.79 |   -16.98 |     1.38 |    0.95 |
| Healthcare                        | ACUTAAS    |  101.37 |     100.00 |   -19.59 |     1.77 |    0.94 |
| Information Technology            | PERSISTENT |   20.46 |      68.31 |   -34.98 |     0.71 |    0.86 |
| Information Technology            | TECHM      |   16.93 |      62.14 |   -29.15 |     0.71 |    0.86 |
| Information Technology            | COFORGE    |   23.79 |      70.37 |   -45.58 |     0.77 |    0.84 |
| Media Entertainment & Publication | PFOCUS     |   30.64 |      84.16 |   -44.34 |     0.75 |    1.00 |
| Media Entertainment & Publication | PVRINOX    |    0.09 |      35.88 |   -51.22 |     0.16 |    0.67 |
| Media Entertainment & Publication | SUNTV      |   -5.93 |      24.49 |   -48.32 |    -0.01 |    0.58 |
| Metals & Mining                   | JSWSTEEL   |   16.09 |     100.00 |   -14.95 |     0.72 |    0.94 |
| Metals & Mining                   | LLOYDSME   |   37.71 |      95.06 |   -33.05 |     1.02 |    0.86 |
| Metals & Mining                   | HINDALCO   |   17.63 |      90.53 |   -26.23 |     0.70 |    0.82 |
| Oil Gas & Consumable Fuels        | AEGISLOG   |   66.05 |      60.41 |   -38.36 |     1.23 |    0.81 |
| Oil Gas & Consumable Fuels        | BPCL       |   13.82 |      67.49 |   -34.59 |     0.57 |    0.81 |
| Oil Gas & Consumable Fuels        | HINDPETRO  |   21.27 |      65.02 |   -36.05 |     0.71 |    0.81 |
| Power                             | NAVA       |   33.61 |      80.25 |   -44.67 |     0.88 |    0.84 |
| Power                             | ADANIPOWER |   23.24 |      65.64 |   -49.95 |     0.70 |    0.76 |
| Power                             | POWERGRID  |    8.29 |      39.92 |   -29.56 |     0.44 |    0.76 |
| Realty                            | EMBASSY    |   15.44 |      99.59 |   -11.65 |     0.90 |    0.97 |
| Realty                            | BIRET      |   17.67 |      96.49 |   -14.70 |     1.09 |    0.95 |
| Realty                            | PHOENIXLTD |   26.24 |      75.10 |   -31.63 |     0.82 |    0.85 |
| Services                          | ADANIPORTS |   21.91 |      68.93 |   -33.78 |     0.77 |    0.89 |
| Services                          | INDIGO     |   22.98 |      62.14 |   -35.94 |     0.83 |    0.83 |
| Services                          | REDINGTON  |   26.29 |      82.10 |   -38.00 |     0.74 |    0.83 |
| Telecommunication                 | BHARTIARTL |   27.50 |      80.45 |   -18.77 |     1.21 |    1.00 |
| Telecommunication                 | INDUSTOWER |   27.90 |      75.72 |   -30.70 |     0.91 |    0.87 |
| Telecommunication                 | STLTECH    |   58.15 |      46.71 |   -59.53 |     1.08 |    0.77 |
| Textiles                          | KPRMILL    |   15.73 |      72.43 |   -37.64 |     0.57 |    0.87 |
| Textiles                          | VTL        |    9.47 |      65.23 |   -35.36 |     0.43 |    0.80 |
| Textiles                          | WELSPUNLIV |   24.18 |      43.62 |   -48.41 |     0.70 |    0.67 |

## Sector leaders walk-forward
|    year |   leaders% |   all_stocks% |   nifty% |     n |
|--------:|-----------:|--------------:|---------:|------:|
| 2017.00 |      62.76 |         69.70 |    28.75 | 20.00 |
| 2018.00 |      -4.05 |        -12.42 |     4.03 | 20.00 |
| 2019.00 |       7.77 |         -1.32 |    12.75 | 20.00 |
| 2020.00 |      18.63 |         31.83 |    14.77 | 20.00 |
| 2021.00 |      58.56 |         70.83 |    23.79 | 20.00 |
| 2022.00 |      -7.68 |         15.54 |     2.72 | 20.00 |
| 2023.00 |      55.51 |         64.66 |    19.42 | 20.00 |
| 2024.00 |      40.39 |         33.44 |     8.75 | 20.00 |
| 2025.00 |       6.99 |          7.79 |    10.05 | 20.00 |
| 2026.00 |       9.34 |          5.78 |    -2.81 | 20.00 |

## Correlation
avg pair 0.24, within sector 0.31, across 0.24

|                                   |   Automobile and Auto Components |   Capital Goods |   Chemicals |   Construction |   Construction Materials |   Consumer Durables |   Consumer Services |   Diversified |   Fast Moving Consumer Goods |   Financial Services |   Healthcare |   Information Technology |   Media Entertainment & Publication |   Metals & Mining |   Oil Gas & Consumable Fuels |   Power |   Realty |   Services |   Telecommunication |   Textiles |
|:----------------------------------|---------------------------------:|----------------:|------------:|---------------:|-------------------------:|--------------------:|--------------------:|--------------:|-----------------------------:|---------------------:|-------------:|-------------------------:|------------------------------------:|------------------:|-----------------------------:|--------:|---------:|-----------:|--------------------:|-----------:|
| Automobile and Auto Components    |                             1    |            0.83 |        0.8  |           0.81 |                     0.72 |                0.78 |                0.79 |          0.38 |                         0.74 |                 0.85 |         0.71 |                     0.59 |                                0.56 |              0.69 |                         0.68 |    0.74 |     0.73 |       0.79 |                0.72 |       0.57 |
| Capital Goods                     |                             0.83 |            1    |        0.85 |           0.87 |                     0.63 |                0.74 |                0.75 |          0.37 |                         0.71 |                 0.82 |         0.72 |                     0.56 |                                0.61 |              0.75 |                         0.73 |    0.81 |     0.71 |       0.83 |                0.78 |       0.59 |
| Chemicals                         |                             0.8  |            0.85 |        1    |           0.81 |                     0.65 |                0.74 |                0.76 |          0.33 |                         0.76 |                 0.8  |         0.75 |                     0.61 |                                0.6  |              0.69 |                         0.69 |    0.73 |     0.7  |       0.8  |                0.72 |       0.62 |
| Construction                      |                             0.81 |            0.87 |        0.81 |           1    |                     0.65 |                0.69 |                0.73 |          0.33 |                         0.68 |                 0.85 |         0.65 |                     0.57 |                                0.57 |              0.71 |                         0.74 |    0.8  |     0.71 |       0.81 |                0.75 |       0.56 |
| Construction Materials            |                             0.72 |            0.63 |        0.65 |           0.65 |                     1    |                0.67 |                0.66 |          0.32 |                         0.61 |                 0.75 |         0.54 |                     0.48 |                                0.41 |              0.63 |                         0.6  |    0.61 |     0.63 |       0.69 |                0.56 |       0.45 |
| Consumer Durables                 |                             0.78 |            0.74 |        0.74 |           0.69 |                     0.67 |                1    |                0.75 |          0.35 |                         0.73 |                 0.77 |         0.65 |                     0.53 |                                0.52 |              0.61 |                         0.6  |    0.66 |     0.7  |       0.72 |                0.65 |       0.51 |
| Consumer Services                 |                             0.79 |            0.75 |        0.76 |           0.73 |                     0.66 |                0.75 |                1    |          0.37 |                         0.75 |                 0.79 |         0.66 |                     0.61 |                                0.52 |              0.64 |                         0.63 |    0.67 |     0.74 |       0.76 |                0.7  |       0.52 |
| Diversified                       |                             0.38 |            0.37 |        0.33 |           0.33 |                     0.32 |                0.35 |                0.37 |          1    |                         0.35 |                 0.4  |         0.3  |                     0.24 |                                0.21 |              0.3  |                         0.27 |    0.32 |     0.41 |       0.34 |                0.32 |       0.19 |
| Fast Moving Consumer Goods        |                             0.74 |            0.71 |        0.76 |           0.68 |                     0.61 |                0.73 |                0.75 |          0.35 |                         1    |                 0.74 |         0.65 |                     0.52 |                                0.49 |              0.56 |                         0.58 |    0.65 |     0.67 |       0.7  |                0.59 |       0.52 |
| Financial Services                |                             0.85 |            0.82 |        0.8  |           0.85 |                     0.75 |                0.77 |                0.79 |          0.4  |                         0.74 |                 1    |         0.7  |                     0.6  |                                0.55 |              0.74 |                         0.73 |    0.79 |     0.78 |       0.83 |                0.74 |       0.54 |
| Healthcare                        |                             0.71 |            0.72 |        0.75 |           0.65 |                     0.54 |                0.65 |                0.66 |          0.3  |                         0.65 |                 0.7  |         1    |                     0.54 |                                0.53 |              0.6  |                         0.59 |    0.65 |     0.61 |       0.68 |                0.62 |       0.51 |
| Information Technology            |                             0.59 |            0.56 |        0.61 |           0.57 |                     0.48 |                0.53 |                0.61 |          0.24 |                         0.52 |                 0.6  |         0.54 |                     1    |                                0.43 |              0.5  |                         0.48 |    0.51 |     0.58 |       0.67 |                0.52 |       0.4  |
| Media Entertainment & Publication |                             0.56 |            0.61 |        0.6  |           0.57 |                     0.41 |                0.52 |                0.52 |          0.21 |                         0.49 |                 0.55 |         0.53 |                     0.43 |                                1    |              0.49 |                         0.48 |    0.57 |     0.51 |       0.57 |                0.52 |       0.45 |
| Metals & Mining                   |                             0.69 |            0.75 |        0.69 |           0.71 |                     0.63 |                0.61 |                0.64 |          0.3  |                         0.56 |                 0.74 |         0.6  |                     0.5  |                                0.49 |              1    |                         0.71 |    0.74 |     0.61 |       0.72 |                0.66 |       0.47 |
| Oil Gas & Consumable Fuels        |                             0.68 |            0.73 |        0.69 |           0.74 |                     0.6  |                0.6  |                0.63 |          0.27 |                         0.58 |                 0.73 |         0.59 |                     0.48 |                                0.48 |              0.71 |                         1    |    0.75 |     0.59 |       0.71 |                0.65 |       0.48 |
| Power                             |                             0.74 |            0.81 |        0.73 |           0.8  |                     0.61 |                0.66 |                0.67 |          0.32 |                         0.65 |                 0.79 |         0.65 |                     0.51 |                                0.57 |              0.74 |                         0.75 |    1    |     0.65 |       0.77 |                0.7  |       0.55 |
| Realty                            |                             0.73 |            0.71 |        0.7  |           0.71 |                     0.63 |                0.7  |                0.74 |          0.41 |                         0.67 |                 0.78 |         0.61 |                     0.58 |                                0.51 |              0.61 |                         0.59 |    0.65 |     1    |       0.73 |                0.62 |       0.49 |
| Services                          |                             0.79 |            0.83 |        0.8  |           0.81 |                     0.69 |                0.72 |                0.76 |          0.34 |                         0.7  |                 0.83 |         0.68 |                     0.67 |                                0.57 |              0.72 |                         0.71 |    0.77 |     0.73 |       1    |                0.74 |       0.58 |
| Telecommunication                 |                             0.72 |            0.78 |        0.72 |           0.75 |                     0.56 |                0.65 |                0.7  |          0.32 |                         0.59 |                 0.74 |         0.62 |                     0.52 |                                0.52 |              0.66 |                         0.65 |    0.7  |     0.62 |       0.74 |                1    |       0.52 |
| Textiles                          |                             0.57 |            0.59 |        0.62 |           0.56 |                     0.45 |                0.51 |                0.52 |          0.19 |                         0.52 |                 0.54 |         0.51 |                     0.4  |                                0.45 |              0.47 |                         0.48 |    0.55 |     0.49 |       0.58 |                0.52 |       1    |

### Leaders' correlation
|            |   EICHERMOT |   WELCORP |   PRIVISCL |   CEMPRO |   GRASIM |   AMBER |   NYKAA |   GODREJIND |   MARICO |   FEDERALBNK |   LAURUSLABS |   PERSISTENT |   PFOCUS |   JSWSTEEL |   AEGISLOG |   NAVA |   EMBASSY |   ADANIPORTS |   BHARTIARTL |   KPRMILL |
|:-----------|------------:|----------:|-----------:|---------:|---------:|--------:|--------:|------------:|---------:|-------------:|-------------:|-------------:|---------:|-----------:|-----------:|-------:|----------:|-------------:|-------------:|----------:|
| EICHERMOT  |        1    |      0.2  |       0.08 |     0.18 |     0.43 |    0.36 |    0.27 |        0.27 |     0.28 |         0.31 |         0.28 |         0.17 |     0.13 |       0.43 |       0.11 |   0.29 |      0.04 |         0.37 |         0.24 |      0.1  |
| WELCORP    |        0.2  |      1    |       0.15 |     0.21 |     0.22 |    0.31 |    0.24 |        0.2  |     0.11 |         0.17 |         0.27 |         0.14 |     0.22 |       0.34 |       0.21 |   0.31 |      0.06 |         0.34 |         0.15 |      0.13 |
| PRIVISCL   |        0.08 |      0.15 |       1    |     0.13 |     0.14 |    0.18 |    0.17 |        0.06 |     0.02 |         0.16 |         0.23 |         0.11 |     0.16 |       0.12 |       0.18 |   0.26 |      0.03 |         0.21 |         0.05 |      0.14 |
| CEMPRO     |        0.18 |      0.21 |       0.13 |     1    |     0.23 |    0.19 |    0.13 |        0.18 |     0.12 |         0.15 |         0.16 |         0.12 |     0.13 |       0.19 |       0.12 |   0.21 |      0.12 |         0.36 |         0.12 |      0.13 |
| GRASIM     |        0.43 |      0.22 |       0.14 |     0.23 |     1    |    0.31 |    0.3  |        0.19 |     0.23 |         0.33 |         0.28 |         0.24 |     0.1  |       0.54 |       0.16 |   0.29 |      0.05 |         0.41 |         0.27 |      0.15 |
| AMBER      |        0.36 |      0.31 |       0.18 |     0.19 |     0.31 |    1    |    0.26 |        0.28 |     0.2  |         0.17 |         0.28 |         0.2  |     0.19 |       0.31 |       0.16 |   0.35 |      0.06 |         0.32 |         0.19 |      0.15 |
| NYKAA      |        0.27 |      0.24 |       0.17 |     0.13 |     0.3  |    0.26 |    1    |        0.15 |     0.23 |         0.22 |         0.26 |         0.21 |     0.06 |       0.31 |       0.13 |   0.3  |      0.04 |         0.28 |         0.24 |      0.17 |
| GODREJIND  |        0.27 |      0.2  |       0.06 |     0.18 |     0.19 |    0.28 |    0.15 |        1    |     0.17 |         0.19 |         0.13 |         0.14 |     0.11 |       0.26 |       0.12 |   0.21 |      0.16 |         0.25 |         0.09 |      0.14 |
| MARICO     |        0.28 |      0.11 |       0.02 |     0.12 |     0.23 |    0.2  |    0.23 |        0.17 |     1    |         0.13 |         0.18 |         0.13 |     0.13 |       0.24 |       0.07 |   0.17 |      0.02 |         0.24 |         0.22 |      0.11 |
| FEDERALBNK |        0.31 |      0.17 |       0.16 |     0.15 |     0.33 |    0.17 |    0.22 |        0.19 |     0.13 |         1    |         0.21 |         0.21 |     0.08 |       0.31 |       0.18 |   0.28 |      0.1  |         0.28 |         0.16 |      0.09 |
| LAURUSLABS |        0.28 |      0.27 |       0.23 |     0.16 |     0.28 |    0.28 |    0.26 |        0.13 |     0.18 |         0.21 |         1    |         0.21 |     0.17 |       0.28 |       0.14 |   0.34 |      0.05 |         0.3  |         0.11 |      0.16 |
| PERSISTENT |        0.17 |      0.14 |       0.11 |     0.12 |     0.24 |    0.2  |    0.21 |        0.14 |     0.13 |         0.21 |         0.21 |         1    |     0.08 |       0.22 |       0.09 |   0.22 |      0.04 |         0.25 |         0.18 |      0.11 |
| PFOCUS     |        0.13 |      0.22 |       0.16 |     0.13 |     0.1  |    0.19 |    0.06 |        0.11 |     0.13 |         0.08 |         0.17 |         0.08 |     1    |       0.17 |       0.08 |   0.15 |      0.07 |         0.21 |         0.11 |      0.14 |
| JSWSTEEL   |        0.43 |      0.34 |       0.12 |     0.19 |     0.54 |    0.31 |    0.31 |        0.26 |     0.24 |         0.31 |         0.28 |         0.22 |     0.17 |       1    |       0.18 |   0.32 |      0.07 |         0.43 |         0.32 |      0.12 |
| AEGISLOG   |        0.11 |      0.21 |       0.18 |     0.12 |     0.16 |    0.16 |    0.13 |        0.12 |     0.07 |         0.18 |         0.14 |         0.09 |     0.08 |       0.18 |       1    |   0.24 |      0.07 |         0.2  |        -0.01 |      0.21 |
| NAVA       |        0.29 |      0.31 |       0.26 |     0.21 |     0.29 |    0.35 |    0.3  |        0.21 |     0.17 |         0.28 |         0.34 |         0.22 |     0.15 |       0.32 |       0.24 |   1    |      0.04 |         0.38 |         0.14 |      0.22 |
| EMBASSY    |        0.04 |      0.06 |       0.03 |     0.12 |     0.05 |    0.06 |    0.04 |        0.16 |     0.02 |         0.1  |         0.05 |         0.04 |     0.07 |       0.07 |       0.07 |   0.04 |      1    |         0.05 |         0.05 |      0.05 |
| ADANIPORTS |        0.37 |      0.34 |       0.21 |     0.36 |     0.41 |    0.32 |    0.28 |        0.25 |     0.24 |         0.28 |         0.3  |         0.25 |     0.21 |       0.43 |       0.2  |   0.38 |      0.05 |         1    |         0.29 |      0.23 |
| BHARTIARTL |        0.24 |      0.15 |       0.05 |     0.12 |     0.27 |    0.19 |    0.24 |        0.09 |     0.22 |         0.16 |         0.11 |         0.18 |     0.11 |       0.32 |      -0.01 |   0.14 |      0.05 |         0.29 |         1    |      0.09 |
| KPRMILL    |        0.1  |      0.13 |       0.14 |     0.13 |     0.15 |    0.15 |    0.17 |        0.14 |     0.11 |         0.09 |         0.16 |         0.11 |     0.14 |       0.12 |       0.21 |   0.22 |      0.05 |         0.23 |         0.09 |      1    |

### Leaders' beta
|            |    0 |
|:-----------|-----:|
| EICHERMOT  | 1.13 |
| WELCORP    | 0.9  |
| PRIVISCL   | 0.61 |
| CEMPRO     | 1.05 |
| GRASIM     | 1.09 |
| AMBER      | 1.37 |
| NYKAA      | 0.88 |
| GODREJIND  | 1.02 |
| MARICO     | 0.56 |
| FEDERALBNK | 0.8  |
| LAURUSLABS | 0.88 |
| PERSISTENT | 1.01 |
| PFOCUS     | 0.79 |
| JSWSTEEL   | 1.13 |
| AEGISLOG   | 0.8  |
| NAVA       | 1.26 |
| EMBASSY    | 0.15 |
| ADANIPORTS | 1.2  |
| BHARTIARTL | 0.8  |
| KPRMILL    | 0.67 |

## Live signals on the last day
- breakout_20d_volume: AEGISLOG
- breakout_20d_volume: BOSCHLTD
- breakout_20d_volume: JBMA
- breakout_20d_volume: LTTS
- breakout_20d_volume: POLYMED
- breakout_20d_volume: SJVN
- ema20_50_cross: ALKEM
- gap_up_volume: SJVN
- golden_cross: CEATLTD
- golden_cross: HDFCAMC
- macd_cross_above_zero: ACUTAAS
- macd_cross_above_zero: SCHAEFFLER
- macd_cross_above_zero: SJVN
- macd_cross_above_zero: TITAN
- new_52w_high: AEGISLOG
- new_52w_high: LTTS
- new_52w_high: POLYMED
- nr7_breakout: ABDL
- nr7_breakout: ICICIGI
- nr7_breakout: INOXWIND
- nr7_breakout: REDINGTON
- nr7_breakout: SANSERA
- pullback_to_ema20: ABDL
- pullback_to_ema20: ACE
- pullback_to_ema20: BHARATFORG
- pullback_to_ema20: BOSCHLTD
- pullback_to_ema20: CPPLUS
- pullback_to_ema20: EMCURE
- pullback_to_ema20: GESHIP
- pullback_to_ema20: HDFCBANK
- pullback_to_ema20: IOC
- pullback_to_ema20: ITCHOTELS
- pullback_to_ema20: KFINTECH
- pullback_to_ema20: KPRMILL
- pullback_to_ema20: MARICO
- pullback_to_ema20: MEESHO
- pullback_to_ema20: MSUMI
- pullback_to_ema20: PETRONET
- pullback_to_ema20: PHOENIXLTD
- pullback_to_ema20: PWL
- pullback_to_ema20: RBLBANK
- pullback_to_ema20: SHRIPISTON
- pullback_to_ema20: SIEMENS
- pullback_to_ema20: TATACONSUM
- pullback_to_ema20: WOCKPHARMA
- rsi2_oversold_uptrend: ABCAPITAL
- rsi2_oversold_uptrend: ADANIPORTS
- rsi2_oversold_uptrend: ANGELONE
- rsi2_oversold_uptrend: ANURAS
- rsi2_oversold_uptrend: BALRAMCHIN
- rsi2_oversold_uptrend: CAMS
- rsi2_oversold_uptrend: CASTROLIND
- rsi2_oversold_uptrend: CDSL
- rsi2_oversold_uptrend: CEATLTD
- rsi2_oversold_uptrend: DEEPAKFERT
- rsi2_oversold_uptrend: DELHIVERY
- rsi2_oversold_uptrend: EIHOTEL
- rsi2_oversold_uptrend: GLAXO
- rsi2_oversold_uptrend: GODREJPROP
- rsi2_oversold_uptrend: HDFCBANK
- rsi2_oversold_uptrend: HDFCLIFE
- rsi2_oversold_uptrend: INDIGO
- rsi2_oversold_uptrend: KOTAKBANK
- rsi2_oversold_uptrend: LALPATHLAB
- rsi2_oversold_uptrend: LEMONTREE
- rsi2_oversold_uptrend: LTFOODS
- rsi2_oversold_uptrend: NAUKRI
- rsi2_oversold_uptrend: OBEROIRLTY
- rsi2_oversold_uptrend: PIDILITIND
- rsi2_oversold_uptrend: PNBHOUSING
- rsi2_oversold_uptrend: SOLARINDS
- rsi2_oversold_uptrend: SUNTV
- rsi2_oversold_uptrend: TRIDENT
- rsi2_oversold_uptrend: TVSMOTOR
- rsi2_oversold_uptrend: UNOMINDA
- rsi2_oversold_uptrend: WELSPUNLIV
- support_bounce: ACC
- support_bounce: AIAENG
- support_bounce: AMBUJACEM
- support_bounce: ANANTRAJ
- support_bounce: APTUS
- support_bounce: BERGEPAINT
- support_bounce: CAPLIPOINT
- support_bounce: CGCL
- support_bounce: ESCORTS
- support_bounce: HOMEFIRST
- support_bounce: HYUNDAI
- support_bounce: IFCI
- support_bounce: IIFL
- support_bounce: JBMA
- support_bounce: JIOFIN
- support_bounce: KAYNES
- support_bounce: KSB
- support_bounce: MANAPPURAM
- support_bounce: NIACL
- support_bounce: NSLNISP
- support_bounce: OIL
- support_bounce: OLECTRA
- support_bounce: ONESOURCE
- support_bounce: PCBL
- support_bounce: RITES
- support_bounce: RVNL
- support_bounce: SAIL
- support_bounce: TARIL
- support_bounce: TMPV
- support_bounce: USHAMART
- support_break_AVOID: AFCONS
- support_break_AVOID: ATUL
- support_break_AVOID: AWL
- support_break_AVOID: BATAINDIA
- support_break_AVOID: BSOFT
- support_break_AVOID: CHAMBLFERT
- support_break_AVOID: CLEAN
- support_break_AVOID: HEXT
- support_break_AVOID: HONAUT
- support_break_AVOID: IDBI
- support_break_AVOID: IDEA
- support_break_AVOID: INDIAMART
- support_break_AVOID: IRCTC
- support_break_AVOID: KARURVYSYA
- support_break_AVOID: KEI
- support_break_AVOID: NCC
- support_break_AVOID: NMDC
- support_break_AVOID: PAGEIND
- support_break_AVOID: PFC
- support_break_AVOID: PIIND
- support_break_AVOID: POLYCAB
- support_break_AVOID: RRKABEL
- support_break_AVOID: TATAPOWER
- support_break_AVOID: THANGAMAYL
- support_break_AVOID: TIINDIA
- support_break_AVOID: ZEEL
- three_down_days_uptrend: ADANIPORTS
- three_down_days_uptrend: BALRAMCHIN
- three_down_days_uptrend: BHEL
- three_down_days_uptrend: CAMS
- three_down_days_uptrend: CEATLTD
- three_down_days_uptrend: DELHIVERY
- three_down_days_uptrend: DLF
- three_down_days_uptrend: EIHOTEL
- three_down_days_uptrend: GLAXO
- three_down_days_uptrend: GODREJPROP
- three_down_days_uptrend: HDFCBANK
- three_down_days_uptrend: HDFCLIFE
- three_down_days_uptrend: INDIGO
- three_down_days_uptrend: IPCALAB
- three_down_days_uptrend: LALPATHLAB
- three_down_days_uptrend: LEMONTREE
- three_down_days_uptrend: NAUKRI
- three_down_days_uptrend: OBEROIRLTY
- three_down_days_uptrend: PNBHOUSING
- three_down_days_uptrend: PVRINOX
- three_down_days_uptrend: RKFORGE
- three_down_days_uptrend: SUNTV
- three_down_days_uptrend: TRIDENT
- three_down_days_uptrend: UNOMINDA
- three_down_days_uptrend: WELSPUNLIV