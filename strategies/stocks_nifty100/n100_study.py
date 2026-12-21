"""Nifty 100: stability ranking (2016-2026) and simple long-only strategies, yearly, with costs."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(sys.argv[1])
names = pd.read_csv(D / "n100_today.csv").set_index("Symbol")  # NSE ind_nifty100list.csv, Dec 2026
px = {}
for p in (D / "px").glob("*.csv"):
    if p.stem not in names.index and p.stem != "_NSEI":
        continue
    s = pd.read_csv(p, parse_dates=["day"]).drop_duplicates("day").set_index("day")["adj"]
    px[p.stem] = s
P = pd.DataFrame(px).sort_index()
P = P[P.index.day_of_week < 5]
nifty = P.pop("_NSEI").ffill()
P = P.ffill(limit=5)
R = P.pct_change(fill_method=None)
nr = nifty.pct_change()
START, END = "2016-01-01", "2026-12-18"
YEARS = list(range(2016, 2027))
COST = 0.002      # per side: STT 0.1%, exchange/stamp/GST/DP + slippage
CASH_YIELD = 0.06 # liquid fund while out of the market

# ---------- 1. stability ranking ----------
full = [s for s in P if P[s].loc[:"2016-01-08"].notna().sum() > 200]
rows = []
for s in full:
    x = P[s].loc[START:END].dropna()
    r = x.pct_change().dropna()
    yr = x.groupby(x.index.year).last() / x.groupby(x.index.year).last().shift(1) - 1
    yr.loc[2016] = x.loc["2016"].iloc[-1] / x.iloc[0] - 1
    yr = yr.sort_index()
    dd = (x / x.cummax() - 1).min()
    yrs = (x.index[-1] - x.index[0]).days / 365.25
    b = r.cov(nr.loc[r.index]) / nr.loc[r.index].var()
    rows.append({"sym": s, "industry": names.loc[s, "Industry"], "cagr": (x.iloc[-1] / x.iloc[0]) ** (1 / yrs) - 1,
                 "vol": r.std() * np.sqrt(252), "maxdd": dd, "worst_year": yr.min(), "losing_years": int((yr < 0).sum()),
                 "beta": b})
st = pd.DataFrame(rows).set_index("sym")
# stability = low volatility, small drawdown, few losing years, mild worst year (equal weight of the four ranks)
st["score"] = (st["vol"].rank() + (-st["maxdd"]).rank() + st["losing_years"].rank() + (-st["worst_year"]).rank()) / 4
st = st.sort_values("score")
st.to_csv(D / "stability.csv")
print(f"Stocks in today's Nifty 100 with full 2016-2026 history: {len(full)} of {len(P.columns)}\n")
print("MOST STABLE 25 (lower score = steadier). CAGR is 2016-2026 incl. dividends.")
print(f"{'stock':<12}{'industry':<34}{'CAGR':>6}{'vol':>6}{'maxDD':>7}{'worst yr':>9}{'lose yrs':>9}{'beta':>6}")
for s, r in st.head(25).iterrows():
    print(f"{s:<12}{r.industry[:33]:<34}{r.cagr:>6.1%}{r.vol:>6.0%}{r.maxdd:>7.0%}{r.worst_year:>9.0%}{r.losing_years:>6}/11{r.beta:>6.2f}")
print(f"\nNifty 50: CAGR {(nifty.loc[:END].iloc[-1]/nifty.loc[START:].iloc[0])**(1/11)-1:.1%}, vol {nr.loc[START:END].std()*np.sqrt(252):.0%}, maxDD {(nifty.loc[START:END]/nifty.loc[START:END].cummax()-1).min():.0%}")
print(f"Median of the {len(full)}: CAGR {st.cagr.median():.1%}, vol {st.vol.median():.0%}, losing years {st.losing_years.median():.0f}/11\n")

# ---------- 2. strategies, monthly rebalance, chosen with data up to the rebalance day only ----------
month_ends = P.loc["2015-12-01":END].groupby(P.loc["2015-12-01":END].index.to_period("M")).tail(1).index
vol252 = R.rolling(252, min_periods=200).std()
mom = P.shift(21) / P.shift(252) - 1             # 12-1 month momentum
sma200 = P.rolling(200, min_periods=180).mean()
nsma200 = nifty.rolling(200).mean()
vol3y = R.rolling(756, min_periods=500).std()


def pick(name, d):
    ok = P.loc[d].notna() & vol252.loc[d].notna() & mom.loc[d].notna()
    u = ok[ok].index
    if name == "Equal weight, all":
        return list(u)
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
for y in YEARS[3:]:
    past = {n: np.prod([1 + yr[p] for p in YEARS if p < y]) for n, yr in out.items() if not n.startswith("Nifty")}
    best = max(past, key=past.get)
    wf.append(out[best][y])
    print(f"  {y}: {best:<46} -> {out[best][y]:+.1%}")
print(f"  walk-forward CAGR {np.prod([1 + v for v in wf]) ** (1 / len(wf)) - 1:+.1%} over {len(wf)} years, losing years {sum(v < 0 for v in wf)}")
print(f"  Nifty 50 same years: CAGR {np.prod([1 + out['Nifty 50 buy and hold (no costs)'][y] for y in YEARS[3:]]) ** (1 / len(wf)) - 1:+.1%}")
