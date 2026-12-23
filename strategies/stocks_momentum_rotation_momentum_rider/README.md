# Momentum Rider

*Nifty 500 momentum rotation, stocks, hold at most 6 months*

**Once a month, own the 20 strongest of the 200 most traded Nifty 500 stocks (6-month
return, skipping the last month), at most 2 per industry, with half the capital. The other
half stays in a liquid fund. When Nifty is below its 200-day average, sell everything.**

Fixed rules, nothing random and nothing fitted to the test years: the same textbook
settings were used in the backtest and here. Full rules are in the header of `signal.py`.

Stage: **Research, paper candidate.** It suggests trades and sends no orders. Within
AGENTS.md section 10: Nifty 500, delivery, long only, 2.5% a stock, at most 2 an industry.

## Run it

On the last trading day of each month, **after 15:30 IST**, from the repo root:

```bash
python3 strategies/stocks_momentum_rotation_momentum_rider/signal.py --capital 2000000 --holdings my_holdings.csv
```

| Input | Does |
|---|---|
| Prices | Downloaded automatically (Yahoo) into `data/stocks/ohlc/` (git-ignored) |
| `--capital` | Total capital; each stock gets 2.5% (default ₹20 L paper) |
| `--holdings` | Your current stocks: CSV with `symbol,bought_on` (leave out for a fresh start) |
| `--offline` | Use the cached prices |
| `--day 2024-06-28` | Replay a past month-end (not logged) |

It prints SELL, KEEP and BUY lists with reasons and share counts, and appends each action
to `logs/signal_log.csv` (append-only). Place the orders the next morning as limit orders.

## Backtest (2015–2026, `../momentum_rotation/`, costs included)

| | Return per year | Worst fall | Worst year | Years up |
|---|---|---|---|---|
| Nifty 50 | 9.7% | −38% | −5.3% | 10/12 |
| Momentum Rider (200-stock pool) | 13.1% | −10.7% | −0.6% | 11/12 |
| Same rules, 100 largest stocks | 8.5% | −9.1% | −3.3% | 9/12 |

The stock list is today's Nifty 500, so stocks that collapsed are missing (survivorship
bias): **expect about 10% a year with falls near −10%**, with some losing months and
years. Not a guarantee. Paper first for 8 weeks (AGENTS.md section 3).

## Backtest of every entry and exit (backtest.py)

`python3 backtest.py` replays the live rules (`rider.plan`, the same code the app uses) at every
month-end close from 2015, fills at the next open with costs, and writes `trades.csv` and
`results.json` (shown in the Koshava app's Overview and Trades tabs).

| | |
|---|---|
| Return | +13.9% a year (half in stocks, half in a 6% liquid fund) |
| Worst fall | −10.0% (whole account, peak to low) |
| Losing years | 1 of 12 (2019, −0.4%) |
| Trades | 799 closed: 422 won (53%), average +6.3%, average hold 77 days |
| Worst trade | −₹92,532 (COCHINSHIP, Nov 2024) |
| Exits | 509 out of top 40 · 240 market below 200-day · 50 six-month limit |

Needs `data/stocks/ohlc` (fetch with `strategies/pattern_study/download.py`). Today's Nifty 500
list only, so stocks that fell out are missing: expect less. Not a guarantee.
