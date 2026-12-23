ICICIBANK: 759 rule+exit combinations tested

## Highest win rate in TRAINING, and what happened in TEST
| rule                                             | exit                        |   n_train |   win%_train |   avg%_train |   n_test |   win%_test |   avg%_test |   base_win%_test |
|:-------------------------------------------------|:----------------------------|----------:|-------------:|-------------:|---------:|------------:|------------:|-----------------:|
| hammer | above 200 SMA                           | target 0.5 ATR / stop 3 ATR |      20.0 |        100.0 |          1.1 |     13.0 |        92.3 |         0.1 |             87.2 |
| hammer                                           | target 0.5 ATR / stop 3 ATR |      31.0 |         96.8 |          0.8 |     17.0 |        94.1 |         0.3 |             87.2 |
| hammer | Nifty above 200 SMA                     | target 0.5 ATR / stop 3 ATR |      23.0 |         95.7 |          0.6 |     10.0 |       100.0 |         0.6 |             87.2 |
| RSI(14) below 30                                 | target 0.5 ATR / stop 3 ATR |      40.0 |         95.0 |          1.0 |     17.0 |       100.0 |         0.8 |             87.2 |
| touch lower Bollinger band | Nifty above 200 SMA | target 0.5 ATR / stop 3 ATR |     100.0 |         93.0 |          0.6 |     91.0 |        92.3 |         0.1 |             87.2 |
| touch lower Bollinger band                       | target 0.5 ATR / stop 3 ATR |     178.0 |         92.1 |          0.5 |    144.0 |        90.3 |         0.1 |             87.2 |
| touch lower Bollinger band | above 200 SMA       | target 0.5 ATR / stop 3 ATR |     105.0 |         91.4 |          0.4 |     97.0 |        87.6 |        -0.2 |             87.2 |
| bullish engulfing | above 200 SMA                | target 0.5 ATR / stop 3 ATR |      41.0 |         90.2 |          0.4 |     47.0 |        85.1 |        -0.2 |             87.2 |
| MACD crosses zero | above 200 SMA                | target 0.5 ATR / stop 3 ATR |      20.0 |         90.0 |          0.3 |     25.0 |        88.0 |         0.1 |             87.2 |
| MACD crosses zero                                | target 0.5 ATR / stop 3 ATR |      29.0 |         89.7 |          0.3 |     28.0 |        89.3 |         0.2 |             87.2 |
| supertrend-style flip up | Nifty above 200 SMA   | target 0.5 ATR / stop 3 ATR |      28.0 |         89.3 |          0.2 |     16.0 |        81.2 |        -0.5 |             87.2 |
| 9 EMA crosses above 50 EMA                       | target 0.5 ATR / stop 3 ATR |      27.0 |         88.9 |          0.6 |     15.0 |        93.3 |         0.4 |             87.2 |
| MACD crosses signal | above 200 SMA              | target 0.5 ATR / stop 3 ATR |      53.0 |         88.7 |          0.2 |     36.0 |        94.4 |         0.3 |             87.2 |
| doji after 3 down days | Nifty above 200 SMA     | target 0.5 ATR / stop 3 ATR |      26.0 |         88.5 |          0.1 |     23.0 |        87.0 |        -0.2 |             87.2 |
| MACD crosses zero | Nifty above 200 SMA          | target 0.5 ATR / stop 3 ATR |      25.0 |         88.0 |          0.1 |     19.0 |        84.2 |        -0.1 |             87.2 |

## Highest win rate in TEST (hindsight; for reference only)
| rule                                             | exit                        |   n_train |   win%_train |   avg%_train |   n_test |   win%_test |   avg%_test |   base_win%_test |
|:-------------------------------------------------|:----------------------------|----------:|-------------:|-------------:|---------:|------------:|------------:|-----------------:|
| hammer | Nifty above 200 SMA                     | target 0.5 ATR / stop 3 ATR |      23.0 |         95.7 |          0.6 |     10.0 |       100.0 |         0.6 |             87.2 |
| RSI(14) below 30                                 | target 0.5 ATR / stop 3 ATR |      40.0 |         95.0 |          1.0 |     17.0 |       100.0 |         0.8 |             87.2 |
| MACD crosses signal | Nifty above 200 SMA        | target 0.5 ATR / stop 3 ATR |      58.0 |         84.5 |         -0.2 |     31.0 |        96.8 |         0.4 |             87.2 |
| 9 EMA crosses above 21 EMA | Nifty above 200 SMA | target 0.5 ATR / stop 3 ATR |      30.0 |         80.0 |         -0.8 |     23.0 |        95.7 |         0.3 |             87.2 |
| MACD crosses signal | above 200 SMA              | target 0.5 ATR / stop 3 ATR |      53.0 |         88.7 |          0.2 |     36.0 |        94.4 |         0.3 |             87.2 |
| RSI(2) below 10 | Nifty above 200 SMA            | target 0.5 ATR / stop 3 ATR |     129.0 |         84.5 |         -0.2 |     89.0 |        94.4 |         0.3 |             87.2 |
| hammer                                           | target 0.5 ATR / stop 3 ATR |      31.0 |         96.8 |          0.8 |     17.0 |        94.1 |         0.3 |             87.2 |
| 9 EMA crosses above 50 EMA                       | target 0.5 ATR / stop 3 ATR |      27.0 |         88.9 |          0.6 |     15.0 |        93.3 |         0.4 |             87.2 |
| MACD crosses signal                              | target 0.5 ATR / stop 3 ATR |      77.0 |         85.7 |          0.0 |     44.0 |        93.2 |         0.2 |             87.2 |
| 3 down closes | Nifty above 200 SMA              | target 0.5 ATR / stop 3 ATR |     139.0 |         86.3 |         -0.0 |     83.0 |        92.8 |         0.2 |             87.2 |

## Best average return in training that stayed positive and beat base in test
| rule                                             | exit                        |   n_train |   win%_train |   avg%_train |   n_test |   win%_test |   avg%_test |   base_win%_test |
|:-------------------------------------------------|:----------------------------|----------:|-------------:|-------------:|---------:|------------:|------------:|-----------------:|
| touch lower Bollinger band | Nifty above 200 SMA | up after 20d                |     100.0 |         72.0 |          4.9 |     91.0 |        57.1 |         0.6 |             54.7 |
| touch lower Bollinger band | Nifty above 200 SMA | up after 10d                |     100.0 |         58.0 |          3.0 |     91.0 |        59.3 |         0.1 |             53.5 |
| doji after 3 down days | Nifty above 200 SMA     | up after 20d                |      26.0 |         69.2 |          2.9 |     23.0 |        65.2 |         0.7 |             54.7 |
| RSI(14) crosses above 50 | above 200 SMA         | up after 20d                |      65.0 |         63.1 |          2.8 |     58.0 |        62.1 |         1.8 |             54.7 |
| RSI(2) below 10 | Nifty above 200 SMA            | up after 10d                |     129.0 |         56.6 |          2.3 |     89.0 |        59.6 |         1.0 |             53.5 |
| inside bar breakout                              | up after 20d                |      74.0 |         60.8 |          2.1 |     40.0 |        55.0 |         0.8 |             54.7 |
| RSI(2) below 10 | Nifty above 200 SMA            | up after 20d                |     129.0 |         55.8 |          2.1 |     89.0 |        55.1 |         0.8 |             54.7 |
| touch lower Bollinger band                       | up after 20d                |     178.0 |         62.4 |          2.1 |    144.0 |        63.9 |         1.7 |             54.7 |
| RSI(14) crosses above 50 | Nifty above 200 SMA   | up after 20d                |      74.0 |         58.1 |          1.9 |     50.0 |        58.0 |         0.6 |             54.7 |
| 3 down closes | Nifty above 200 SMA              | up after 10d                |     139.0 |         55.4 |          1.8 |     83.0 |        54.2 |         0.5 |             53.5 |
| touch lower Bollinger band | Nifty above 200 SMA | up after 5d                 |     100.0 |         64.0 |          1.8 |     91.0 |        53.8 |         0.2 |             48.3 |
| RSI(14) crosses above 50 | above 200 SMA         | target 3 ATR / stop 1.5 ATR |      65.0 |         49.2 |          1.7 |     58.0 |        41.4 |         0.5 |             40.9 |
| supertrend-style flip up                         | up after 20d                |      42.0 |         57.1 |          1.7 |     27.0 |        63.0 |         2.3 |             54.7 |
| 9 EMA crosses above 21 EMA | above 200 SMA       | up after 20d                |      24.0 |         58.3 |          1.6 |     29.0 |        55.2 |         1.8 |             54.7 |
| RSI(14) crosses above 50                         | up after 20d                |     101.0 |         57.4 |          1.5 |     71.0 |        60.6 |         1.6 |             54.7 |

## Base rate (buy any day)
| rule                | exit                        |   n_train |   win%_train |   avg%_train |   n_test |   win%_test |   avg%_test |   base_win%_test |
|:--------------------|:----------------------------|----------:|-------------:|-------------:|---------:|------------:|------------:|-----------------:|
| any day (base rate) | up after 10d                |    1728.0 |         49.7 |          0.4 |   1208.0 |        53.5 |         0.4 |             53.5 |
| any day (base rate) | up after 1d                 |    1728.0 |         40.2 |         -0.3 |   1208.0 |        39.8 |        -0.2 |             39.8 |
| any day (base rate) | up after 20d                |    1728.0 |         54.3 |          1.1 |   1208.0 |        54.7 |         1.1 |             54.7 |
| any day (base rate) | up after 3d                 |    1728.0 |         45.7 |         -0.1 |   1208.0 |        47.8 |        -0.1 |             47.8 |
| any day (base rate) | up after 5d                 |    1728.0 |         48.2 |          0.0 |   1208.0 |        48.3 |         0.1 |             48.3 |
| any day (base rate) | target 0.5 ATR / stop 3 ATR |    1728.0 |         84.0 |         -0.1 |   1208.0 |        87.2 |        -0.1 |             87.2 |
| any day (base rate) | target 1 ATR / stop 1 ATR   |    1728.0 |         49.2 |         -0.2 |   1208.0 |        51.4 |        -0.2 |             51.4 |
| any day (base rate) | target 1 ATR / stop 2 ATR   |    1728.0 |         65.0 |         -0.1 |   1208.0 |        68.5 |        -0.1 |             68.5 |
| any day (base rate) | target 2 ATR / stop 1 ATR   |    1728.0 |         34.1 |         -0.2 |   1208.0 |        36.9 |        -0.0 |             36.9 |
| any day (base rate) | target 2 ATR / stop 2 ATR   |    1728.0 |         49.8 |          0.0 |   1208.0 |        53.4 |         0.2 |             53.4 |
| any day (base rate) | target 3 ATR / stop 1.5 ATR |    1728.0 |         37.8 |          0.0 |   1208.0 |        40.9 |         0.3 |             40.9 |

combinations at >=90% in train: 9, in test: 17, in both: 6
| rule                                             | exit                        |   n_train |   win%_train |   avg%_train |   n_test |   win%_test |   avg%_test |   base_win%_test |
|:-------------------------------------------------|:----------------------------|----------:|-------------:|-------------:|---------:|------------:|------------:|-----------------:|
| 3 down closes                                    | target 0.5 ATR / stop 3 ATR |     220.0 |         86.4 |          0.0 |    122.0 |        90.2 |         0.2 |             87.2 |
| 3 down closes | Nifty above 200 SMA              | target 0.5 ATR / stop 3 ATR |     139.0 |         86.3 |         -0.0 |     83.0 |        92.8 |         0.2 |             87.2 |
| 3 down closes | above 200 SMA                    | target 0.5 ATR / stop 3 ATR |     135.0 |         86.7 |         -0.1 |     83.0 |        90.4 |         0.2 |             87.2 |
| 9 EMA crosses above 21 EMA                       | target 0.5 ATR / stop 3 ATR |      38.0 |         78.9 |         -0.7 |     33.0 |        90.9 |         0.1 |             87.2 |
| 9 EMA crosses above 21 EMA | Nifty above 200 SMA | target 0.5 ATR / stop 3 ATR |      30.0 |         80.0 |         -0.8 |     23.0 |        95.7 |         0.3 |             87.2 |
| 9 EMA crosses above 50 EMA                       | target 0.5 ATR / stop 3 ATR |      27.0 |         88.9 |          0.6 |     15.0 |        93.3 |         0.4 |             87.2 |
| MACD crosses signal                              | target 0.5 ATR / stop 3 ATR |      77.0 |         85.7 |          0.0 |     44.0 |        93.2 |         0.2 |             87.2 |
| MACD crosses signal | Nifty above 200 SMA        | target 0.5 ATR / stop 3 ATR |      58.0 |         84.5 |         -0.2 |     31.0 |        96.8 |         0.4 |             87.2 |
| MACD crosses signal | above 200 SMA              | target 0.5 ATR / stop 3 ATR |      53.0 |         88.7 |          0.2 |     36.0 |        94.4 |         0.3 |             87.2 |
| MACD crosses zero | above 200 SMA                | target 0.5 ATR / stop 3 ATR |      20.0 |         90.0 |          0.3 |     25.0 |        88.0 |         0.1 |             87.2 |
