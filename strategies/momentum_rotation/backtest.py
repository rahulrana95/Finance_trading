"""Momentum rotation: hold the strongest liquid Nifty 500 stocks, at most 6 months each.

Each month-end (decided on that day's close, traded at the next day's open):
- Universe: the 200 most traded stocks over the past year (by median daily value),
  known at that date (no look-ahead).
- Score: 6-month return skipping the last month (classic momentum).
- Buy the top N, at most 2 per industry (AGENTS.md section 10), equal weight.
- Sell a stock when it drops out of the top 2N, or after 6 months (126 trading days).
- Market filter (variant): when Nifty is below its 200-day average, hold no stocks.
Costs: 0.25% round trip + 0.10% slippage a side. Uninvested cash earns 6% a year.
Caveat: today's Nifty 500 list, so stocks that fell out are missing (survivorship bias).
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OHLC = ROOT / "data/stocks/ohlc"
info = {r["symbol"]: r["industry"] for r in json.loads((ROOT / "v2/backend/src/steady/seeds/nifty500.json").read_text())}
nifty = pd.read_csv(OHLC / "_NSEI.csv", parse_dates=["day"], index_col="day")["close"]
fr = {s: pd.read_csv(OHLC / f"{s}.csv", parse_dates=["day"], index_col="day") for s in info if (OHLC / f"{s}.csv").exists()}
C = pd.DataFrame({s: f.close for s, f in fr.items()}).reindex(nifty.index)
O = pd.DataFrame({s: f.open for s, f in fr.items()}).reindex(nifty.index)
V = pd.DataFrame({s: f.volume * f.close for s, f in fr.items()}).reindex(nifty.index)
COST_SIDE = 0.00125 + 0.001
CASH_DAILY = 1.06 ** (1 / 252) - 1
MAX_HOLD = 126


def run(top_n: int, market_filter: bool, start: str = "2015-01-01", pool_size: int = 200,
        steady: bool = False) -> pd.Series:
    days = C.index
    month_end = days[(days.to_series().dt.month != days.to_series().shift(-1).dt.month).to_numpy()]
    liq = V.rolling(252, min_periods=200).median()
    mom = C.shift(21) / C.shift(126) - 1
    if steady:  # return per unit of daily swing: favours smooth risers
        mom = mom / (C.pct_change().rolling(126).std() * np.sqrt(126))
    up = nifty > nifty.rolling(200).mean()
    ret = O.shift(-1) / O - 1  # open t -> open t+1
    held: dict[str, int] = {}  # symbol -> day index bought
    equity, values = 1.0, []
    weights = pd.Series(dtype=float)
    rebal = set(month_end)
    for i, day in enumerate(days[:-1]):
        if day < pd.Timestamp(start):
            continue
        # trades decided at today's close take effect from tomorrow's open
        r = ret.iloc[i + 1] if i + 1 < len(days) else None
        if day in rebal or any(i - b >= MAX_HOLD for b in held.values()):
            if day in rebal:
                pool = liq.loc[day].dropna().nlargest(pool_size).index
                score = mom.loc[day, pool].dropna().sort_values(ascending=False)
                keep_zone = set(score.index[: 2 * top_n])
                for s in list(held):
                    if s not in keep_zone:
                        held.pop(s)
                if market_filter and not up.loc[day]:
                    held.clear()
                else:
                    per_ind: dict[str, int] = {}
                    for s in held:
                        per_ind[info[s]] = per_ind.get(info[s], 0) + 1
                    for s in score.index:
                        if len(held) >= top_n:
                            break
                        if s in held or per_ind.get(info[s], 0) >= 2:
                            continue
                        held[s] = i
                        per_ind[info[s]] = per_ind.get(info[s], 0) + 1
            for s in [s for s, b in held.items() if i - b >= MAX_HOLD]:
                held.pop(s)
            new_w = pd.Series(1 / top_n, index=list(held))
            turnover = new_w.sub(weights, fill_value=0).abs().sum()
            equity *= 1 - turnover * COST_SIDE
            weights = new_w
        if r is not None and len(weights):
            rr = r.reindex(weights.index).fillna(0)
            equity *= 1 + (weights * rr).sum() + (1 - weights.sum()) * CASH_DAILY
            weights = weights * (1 + rr) / (1 + (weights * rr).sum() + (1 - weights.sum()) * CASH_DAILY)
        elif r is not None:
            equity *= 1 + CASH_DAILY
        values.append((days[i + 1], equity))
    return pd.Series(dict(values))


def stats(eq: pd.Series) -> dict:
    yrs = (eq.index[-1] - eq.index[0]).days / 365.25
    yearly = eq.groupby(eq.index.year).last() / eq.groupby(eq.index.year).first() - 1
    monthly = eq.resample("ME").last().pct_change().dropna()
    return {"CAGR%": 100 * (eq.iloc[-1] ** (1 / yrs) - 1),
            "worst fall%": 100 * (eq / eq.cummax() - 1).min(),
            "worst year%": 100 * yearly.min(), "years up": f"{(yearly > 0).sum()}/{len(yearly)}",
            "months up%": 100 * (monthly > 0).mean(), "worst month%": 100 * monthly.min(),
            "12m periods lost%": 100 * (eq.pct_change(252).dropna() < 0).mean(),
            "worst 12m%": 100 * eq.pct_change(252).min()}


def blend(eq: pd.Series, share: float) -> pd.Series:
    """`share` in the strategy, the rest in cash at 6%, rebalanced monthly."""
    r = eq.pct_change().fillna(0)
    month = r.index.to_series().dt.to_period("M")
    out, value = [], 1.0
    for _, g in r.groupby(month):
        a, b = value * share, value * (1 - share)
        for x in g:
            a *= 1 + x
            b *= 1 + CASH_DAILY
            out.append(a + b)
        value = a + b
    return pd.Series(out, index=r.index)


if __name__ == "__main__":
    n = nifty["2015":]
    bench = n / n.iloc[0]
    rows = {"Nifty 50 (index, no dividends)": stats(bench)}
    curves = {}
    for top in (10, 20):
        for filt in (False, True):
            name = f"Top {top} momentum" + (", cash when Nifty < 200-day" if filt else "")
            curves[name] = run(top, filt)
            rows[name] = stats(curves[name])
    table = pd.DataFrame(rows).T
    print(table.to_markdown(floatfmt=".1f"))
    best = curves["Top 20 momentum, cash when Nifty < 200-day"]
    yearly = (best.groupby(best.index.year).last() / best.groupby(best.index.year).first() - 1) * 100
    ny = (bench.groupby(bench.index.year).last() / bench.groupby(bench.index.year).first() - 1) * 100
    print("\nYear by year, top 20 with market filter vs Nifty:")
    print(pd.DataFrame({"strategy%": yearly, "nifty%": ny}).to_markdown(floatfmt=".1f"))
