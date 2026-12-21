"""Nifty 100: stability ranking (2016-2026) and simple long-only strategies, yearly, with costs."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(sys.argv[1])
import collections, csv
MAP = {r["old"]: r["new"] for r in csv.DictReader(open(D / "map.csv"))}
fo = collections.defaultdict(dict)
for r in csv.DictReader(open(D / "fo_month.csv")):
    fo[r["month"]][r["symbol"]] = float(r["turnover"])
FO_MONTHS = sorted(fo)


def universe(d):
    """Top 100 F&O stocks by futures turnover in the 3 months up to d (known at d)."""
    m = f"{d:%Y-%m}"
    i = FO_MONTHS.index(m)
    tot = collections.Counter()
    for j in range(max(0, i - 2), i + 1):
        tot.update(fo[FO_MONTHS[j]])
    out = []
    for s, _ in tot.most_common(100):
        k = MAP.get(s, s)
        if k not in out:
            out.append(k)
    return out
px = {}
for p in (D / "px").glob("*.csv"):
    s = pd.read_csv(p, parse_dates=["day"]).drop_duplicates("day").set_index("day")["adj"]
    px[p.stem] = s
P = pd.DataFrame(px).sort_index()
P = P[P.index.day_of_week < 5]
nifty = P.pop("_NSEI").ffill()
P = P.ffill(limit=5)
R = P.pct_change(fill_method=None)
nr = nifty.pct_change()
START, END = "2019-01-01", "2026-12-18"
YEARS = list(range(2019, 2027))
COST = 0.002      # per side: STT 0.1%, exchange/stamp/GST/DP + slippage
CASH_YIELD = 0.06 # liquid fund while out of the market

# ---------- 2. strategies, monthly rebalance, chosen with data up to the rebalance day only ----------
month_ends = P.loc["2019-01-01":END].groupby(P.loc["2019-01-01":END].index.to_period("M")).tail(1).index
vol252 = R.rolling(252, min_periods=200).std()
mom = P.shift(21) / P.shift(252) - 1             # 12-1 month momentum
sma200 = P.rolling(200, min_periods=180).mean()
nsma200 = nifty.rolling(200).mean()
vol3y = R.rolling(756, min_periods=500).std()
missing = sorted({MAP.get(x, x) for m in fo for x in fo[m]} - set(P.columns))


def pick(name, d):
    uni = [x for x in universe(d) if x in P.columns]
    if name == "Equal weight, all":
        return [x for x in uni if pd.notna(P.loc[d, x])]
    ok = P.loc[d, uni].notna() & vol252.loc[d, uni].notna() & mom.loc[d, uni].notna()
    u = ok[ok].index
    if name == "Low volatility 20":
        return list(vol252.loc[d, u].nsmallest(20).index)
    if name == "Momentum 20":
        return list(mom.loc[d, u].nlargest(20).index)
    if name == "Momentum 10":
        return list(mom.loc[d, u].nlargest(10).index)
    if name == "Stable momentum 20":  # 50 steadiest by 3-year volatility, then the 20 strongest
        v = vol3y.loc[d, u].dropna()
        return list(mom.loc[d, v.nsmallest(50).index].nlargest(20).index)
    if name == "Each stock above its 200-day avg":
        a = (P.loc[d, u] > sma200.loc[d, u])
        return list(a[a].index), len(u)
    raise KeyError(name)


def backtest(name, market_filter=False):
    daily = pd.Series(0.0, index=P.loc[START:END].index)
    w = pd.Series(dtype=float)
    for i, d in enumerate(month_ends[:-1]):
        res = pick(name, d)
        if isinstance(res, tuple):
            held, n = res
            nw = pd.Series(1 / n, index=held) if held else pd.Series(dtype=float)
        else:
            nw = pd.Series(1 / len(res), index=res)
        if market_filter and nifty.loc[d] < nsma200.loc[d]:
            nw = pd.Series(dtype=float)
        turnover = nw.sub(w, fill_value=0).abs().sum()
        nxt = month_ends[i + 1]
        span = R.loc[d:nxt].iloc[1:]
        if span.empty:
            continue
        cash = 1 - nw.sum()
        # buy-and-hold within the month (weights drift)
        grow = (1 + span[nw.index].fillna(0)).cumprod()
        val = (grow * nw).sum(axis=1) + cash * (1 + CASH_YIELD) ** (np.arange(1, len(span) + 1) / 252)
        dr = val.pct_change().fillna(val.iloc[0] - 1)
        dr.iloc[0] -= turnover * COST
        daily.loc[dr.index] = dr.values
        w = (grow.iloc[-1] * nw) / val.iloc[-1] if len(nw) else nw
    return daily.loc[START:END]


def stats(dr):
    eq = (1 + dr).cumprod()
    yr = (1 + dr).groupby(dr.index.year).prod() - 1
    cagr = eq.iloc[-1] ** (252 / len(dr)) - 1
    return yr, cagr, (eq / eq.cummax() - 1).min(), (1 + dr).groupby(dr.index.to_period("M")).prod().min() - 1


strategies = {"Nifty 50 buy and hold (no costs)": nr.loc[START:END].fillna(0)}
for n in ["Equal weight, all", "Low volatility 20", "Momentum 20", "Momentum 10", "Stable momentum 20", "Each stock above its 200-day avg"]:
    strategies[n] = backtest(n)
for n in ["Low volatility 20", "Momentum 20", "Stable momentum 20"]:
    strategies[n + " + Nifty above 200-day avg"] = backtest(n, market_filter=True)

print("Universe each month: top 100 F&O stocks by futures turnover over the past 3 months (point in time).")
print("YEARLY RETURNS (after 0.2% cost per buy/sell; cash earns 6% when out; before income tax)")
print(f"{'strategy':<46}" + "".join(f"{y:>6}" for y in YEARS) + f"{'CAGR':>7}{'maxDD':>7}{'worst mo':>9}{'lose':>5}")
out = {}
for n, dr in strategies.items():
    yr, cagr, dd, wm = stats(dr)
    out[n] = yr
    print(f"{n:<46}" + "".join(f"{yr.get(y, np.nan):>+6.0%}" for y in YEARS) + f"{cagr:>7.1%}{dd:>7.0%}{wm:>9.0%}{int((yr < 0).sum()):>5}")

# ---------- 3. walk-forward: each year use the strategy with the best CAGR over all earlier years ----------
print("\nWALK-FORWARD (strategy picked each January using earlier years only):")
wf = []
for y in YEARS[2:]:
    past = {n: np.prod([1 + yr[p] for p in YEARS if p < y]) for n, yr in out.items() if not n.startswith("Nifty")}
    best = max(past, key=past.get)
    wf.append(out[best][y])
    print(f"  {y}: {best:<46} -> {out[best][y]:+.1%}")
print(f"  walk-forward CAGR {np.prod([1 + v for v in wf]) ** (1 / len(wf)) - 1:+.1%} over {len(wf)} years, losing years {sum(v < 0 for v in wf)}")
print(f"  Nifty 50 same years: CAGR {np.prod([1 + out['Nifty 50 buy and hold (no costs)'][y] for y in YEARS[2:]]) ** (1 / len(wf)) - 1:+.1%}")
