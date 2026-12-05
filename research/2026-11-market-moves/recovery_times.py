"""How long did recoveries take? For each fall depth and market state: how many falls in the last
3, 5 and 10 years, how many got back to the old 1-year high, the average, fastest and slowest
time to get there, and how many rose 20% within a year. Also each stock's own record.
Months = 21 trading days. Falls whose recovery is still pending are counted as 'not back yet'.
Research only. Run where quality_dips.py runs; writes recovery_times.json."""
import json, numpy as np, pandas as pd, warnings
warnings.filterwarnings("ignore")
src = open("quality_dips.py").read(); exec(src[:src.index("WINDOWS = {")])
LEVELS = (20, 25, 30, 35, 40, 50); END = nifty.index[-1]
ev = []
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
            back = next((k for k in range(t + 1, n) if v[k] >= hi[t]), None)
            f = v[t + 1:t + 253] / v[t]
            mk = nf_depth.get(idx[t], np.nan)
            ev.append(dict(sym=s, date=idx[t], X=X, mkt="deep" if mk >= 15 else "down" if mk >= 10 else "fine", steady=s in good_now,
                           back_m=(back - t) / 21 if back else None, rise20=(f.max() >= 1.2) if t + 252 < n else None))
E = pd.DataFrame(ev)
def stats(g):
    rec = g.back_m.dropna(); yr = g.rise20.dropna()
    return dict(times=int(len(g)), back=int(len(rec)), notYet=int(len(g) - len(rec)),
                avgMonths=round(float(rec.mean()), 1) if len(rec) else None, fastestMonths=round(float(rec.min()), 1) if len(rec) else None,
                slowestMonths=round(float(rec.max()), 1) if len(rec) else None,
                rose20InYearPct=round(100 * float(yr.astype(bool).mean())) if len(yr) else None, withYear=int(len(yr)))
PERIODS = {"3y": END - pd.DateOffset(years=3), "5y": END - pd.DateOffset(years=5), "10y": END - pd.DateOffset(years=10)}
out = {"market": {}, "stocks": {}}
for X in LEVELS:
    for m in ("deep", "down", "fine"):
        for grp, G in (("all", E), ("steady", E[E.steady])):
            g = G[(G.X == X) & (G.mkt == m)]
            out["market"][f"{X}|{m}|{grp}"] = {p: stats(g[g.date >= since]) for p, since in PERIODS.items()}
for s in E.sym.unique():
    g = E[E.sym == s]
    out["stocks"][s] = {str(X): {p: stats(g[(g.X == X) & (g.date >= since)]) for p, since in PERIODS.items()} for X in LEVELS}
    out["stocks"][s]["falls"] = [dict(date=str(r.date.date()), X=int(r.X), mkt=r.mkt, backMonths=None if r.back_m is None or r.back_m != r.back_m else round(r.back_m, 1)) for r in g[g.X == 20].itertuples()]
json.dump(out, open("recovery_times.json", "w"))
for k in ("50|fine|steady", "40|fine|steady", "25|deep|steady", "40|deep|all"): print(k, out["market"][k])
print("KEC", out["stocks"]["KEC"]["50"], out["stocks"]["KEC"]["falls"])
