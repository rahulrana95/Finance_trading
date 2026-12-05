"""Given a stock is already X% below its 1-year high, what is the chance it rises T% from that price
within 1, 3, 6 or 12 months? X = 20, 25, 30, 35, 40, 50%. By market state and business check.
Event = first close at or below X% under the 1-year high (re-armed after the stock is back within
10% of its high, or a year later). Research only. Run where quality_dips.py runs."""
import math, numpy as np, pandas as pd, warnings
warnings.filterwarnings("ignore")
src = open("quality_dips.py").read(); exec(src[:src.index("WINDOWS = {")])
LEVELS = (20, 25, 30, 35, 40, 50); H = {"1m": 21, "3m": 63, "6m": 126, "12m": 252}; TARGETS = (5, 10, 20, 30, 40)
rows = []
for s in meta:
    try: c = prices(f"n500/{s}.json")
    except Exception: continue
    v = c.values; n = len(v); idx = c.index; hi = c.rolling(252, min_periods=120).max().values
    armed = dict.fromkeys(LEVELS, True); last = dict.fromkeys(LEVELS, -999)
    for t in range(252, n):
        d = (1 - v[t] / hi[t]) * 100
        for X in LEVELS:
            if d <= 10 or t - last[X] > 252: armed[X] = True
            if not (armed[X] and d >= X): continue
            armed[X], last[X] = False, t
            if t + 21 >= n: continue
            mk = nf_depth.get(idx[t], np.nan); f = v[t + 1:min(t + 253, n)] / v[t]
            r = dict(sym=s, date=idx[t], X=X, mkt="deep" if mk >= 15 else "down" if mk >= 10 else "fine", steady=s in good_now)
            for hn, hd in H.items(): r[hn] = (f[:hd].max() - 1) * 100 if len(f) >= hd else np.nan
            r["fell20"] = (f.min() - 1) * 100 <= -20 if len(f) >= 252 else np.nan
            rows.append(r)
E = pd.DataFrame(rows)
def cell(g, T, hn):
    x = g[hn].dropna(); return f"{100 * (x >= T).mean():3.0f}%" if len(x) >= 15 else "  - "
for grp, G in (("ALL STOCKS", E), ("STEADY BUSINESSES (today's results)", E[E.steady])):
    for m, lab in (("fine", "market NOT in a fall (Nifty < 10% down)"), ("down", "market in a fall (Nifty 10-15% down)"), ("deep", "DEEP market fall (Nifty 15%+ down)")):
        print(f"\n{grp} | {lab}")
        print("  stock down  falls |" + " | ".join(f"+{T}%: 1m 3m 6m 12m" for T in (5, 10, 20, 30)) + " | fell 20% more")
        for X in LEVELS:
            g = G[(G.X == X) & (G.mkt == m)]
            if len(g) < 15: print(f"  {X:3d}%+   {len(g):6d} | too few"); continue
            print(f"  {X:3d}%+   {len(g):6d} |" + " | ".join(" ".join(cell(g, T, hn) for hn in H) for T in (5, 10, 20, 30)) + f" | {100 * g.fell20.dropna().mean():3.0f}%")
for m in ("deep", "fine"):
    for X in (25, 40):
        g = E[(E.X == X) & (E.mkt == m)]
        print(f"\n{m} market, {X}%: last 5y {len(g[g.date >= '2021-12-01'])} falls, +20% in 12m {100 * (g[g.date >= '2021-12-01']['12m'].dropna() >= 20).mean():.0f}% | last 10y {len(g[g.date >= '2016-12-01'])} falls, {100 * (g[g.date >= '2016-12-01']['12m'].dropna() >= 20).mean():.0f}%")
