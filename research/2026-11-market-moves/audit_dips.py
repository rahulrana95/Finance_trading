"""Audit of the screener's buy rule, the way a trading desk would check it.

Rule under test ("High"): Nifty 15%+ below its 1-year high, stock closes 25%+ below its own
1-year high, steady growing business (today's results: look-ahead, see quality_dips.py),
no demerger-sized one-day drop. Buy at that close.

Checks:
 1. Target ladder: chance of +5/10/15/20/30/40% within 1/3/6/12 months, with a 95% range
    (Wilson) and the number of separate market episodes behind each figure.
 2. Last 5 years vs last 10 years.
 3. Entry refinements: buy at once / wait for a 5% bounce off the low / buy in thirds.
 4. Exit: +20% target vs a -20% stop vs holding 12 months.
 5. Portfolio: Rs 50 L, a fixed slice per signal, sell at +20% or after 12 months.
Research only, closing prices with dividends, 0.25% round-trip cost in the portfolio test.
Run from a folder holding n500/*.json, fund/*.json, lists/n500.csv, data/NIFTY.json.
"""
import csv, json, math, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
src = open("quality_dips.py").read(); exec(src[:src.index("WINDOWS = {")])   # prices(), fundamentals, good_now, nifty, nf_depth
H = {"1 month": 21, "3 months": 63, "6 months": 126, "12 months": 252}
TARGETS = (5, 10, 15, 20, 30, 40)
nf = nf_depth.reindex(nifty.index)
deep = nf >= 15
episodes = (deep & ~deep.shift(1, fill_value=False)).cumsum().where(deep)   # numbered deep-fall spells
rows = []
for s in meta:
    try: c = prices(f"n500/{s}.json")
    except Exception: continue
    v = c.values; n = len(v); idx = c.index; hi = c.rolling(252, min_periods=120).max().values
    worst = pd.Series(v).pct_change().rolling(252, min_periods=1).min().values * -100
    armed, last = True, -999
    for t in range(252, n):
        d = (1 - v[t] / hi[t]) * 100
        if d <= 10 or t - last > 252: armed = True
        if not (armed and d >= 25): continue
        armed, last = False, t
        mk = nf_depth.get(idx[t], np.nan)
        if not mk >= 15 or worst[t] >= 35 or t + 21 >= n: continue
        f = v[t + 1:min(t + 253, n)] / v[t]
        row = dict(sym=s, date=idx[t], depth=d, mkt=mk, steady=s in good_now, ep=episodes.get(idx[t]), full=t + 252 < n, t=t)
        for hn, hd in H.items():
            seg = f[:hd]; row[f"best_{hn}"] = (seg.max() - 1) * 100 if len(seg) >= hd else np.nan
        row["low12"] = (f.min() - 1) * 100; row["end12"] = (f[-1] - 1) * 100 if t + 252 < n else np.nan
        # refinements
        lows = np.minimum.accumulate(v[t:min(t + 253, n)])
        bounce = next((k for k in range(1, min(61, n - t)) if v[t + k] >= lows[k] * 1.05), None)
        row["bounce_px"] = v[t + bounce] / v[t] if bounce else np.nan
        row["bounce_day"] = bounce
        third2 = next((k for k in range(1, min(253, n - t)) if v[t + k] <= v[t] * 0.9), None)
        third3 = next((k for k in range(1, min(253, n - t)) if v[t + k] <= v[t] * 0.8), None)
        buys = [1.0] + ([0.9] if third2 else []) + ([0.8] if third3 else [])
        row["thirds_avg"] = len(buys) / sum(1 / b for b in buys)  # average price for equal money
        row["thirds_filled"] = len(buys)
        rows.append(row)
E = pd.DataFrame(rows)
def wilson(k, n, z=1.96):
    if n == 0: return (np.nan, np.nan)
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (100 * (c - r) / d, 100 * (c + r) / d)
def ladder(g, title):
    print(f"\n{title}: {len(g)} buys, {g.sym.nunique()} stocks, {g.ep.nunique()} separate market falls ({', '.join(str(int(x)) for x in sorted(g.date.dt.year.unique()))})")
    print("  " + f"{'reached':9s}" + "".join(f"{hn:>22s}" for hn in H))
    for T in TARGETS:
        cells = []
        for hn in H:
            x = g[f"best_{hn}"].dropna(); k = int((x >= T).sum()); lo, hi_ = wilson(k, len(x))
            cells.append(f"{100 * k / len(x):5.0f}% ({lo:3.0f}-{hi_:3.0f}) n{len(x):3d}" if len(x) else f"{'-':>22s}")
        print(f"  +{T:<3d}%    " + "".join(f"{c:>22s}" for c in cells))
    h = g.dropna(subset=["end12"])
    print(f"  higher after 12 months {100 * (h.end12 > 0).mean():.0f}% | fell another 10% first {100 * (g.low12 <= -10).mean():.0f}%, 20% {100 * (g.low12 <= -20).mean():.0f}%, 30% {100 * (g.low12 <= -30).mean():.0f}% | worst 12-month result {h.end12.min():+.0f}% | median 12-month result {h.end12.median():+.0f}%")
HIGH = E[E.steady]
ladder(HIGH, "1. HIGH signal, last 10+ years (2015-2026)")
ladder(HIGH[HIGH.date >= "2021-12-01"], "2a. HIGH signal, last 5 years (Dec 2021 - Dec 2026)")
ladder(HIGH[(HIGH.date >= "2016-12-01")], "2b. HIGH signal, last 10 years (Dec 2016 - Dec 2026)")
ladder(E[~E.steady], "   for comparison: same market fall, NOT a steady business")
print("\n   buys per market episode:", HIGH.groupby(HIGH.date.dt.strftime("%Y-%m")).size().groupby(lambda m: m[:4]).sum().to_dict())
ex = HIGH.groupby(HIGH.date.dt.year).apply(lambda g: f"{len(g)} buys, +20% in 12m {100 * (g['best_12 months'] >= 20).mean():.0f}%").to_dict()
print("   by year:", ex)
print("\n3. ENTRY REFINEMENTS (HIGH signal), result measured to the same 12-month window end")
f12 = HIGH.dropna(subset=["end12"])
for nm, px in (("buy at the signal close", 1.0), ):
    print(f"  {nm:38s} +20% within 12m {100 * (f12['best_12 months'] >= 20).mean():.0f}% | avg 12m {f12.end12.mean():+.1f}% | fell 20% more {100 * (f12.low12 <= -20).mean():.0f}%")
b = f12.dropna(subset=["bounce_px"]); miss = len(f12) - len(b)
best_from = lambda g, px: ((1 + g["best_12 months"] / 100) / px - 1) * 100
end_from = lambda g, px: ((1 + g.end12 / 100) / px - 1) * 100
print(f"  {'wait for a 5% bounce off the low':38s} +20% within 12m {100 * (best_from(b, b.bounce_px) >= 20).mean():.0f}% | avg 12m {end_from(b, b.bounce_px).mean():+.1f}% | no bounce within 60 days: {miss} | avg price vs signal {100 * (b.bounce_px.mean() - 1):+.1f}%")
print(f"  {'buy in thirds (now, -10%, -20%)':38s} +20% within 12m (from avg price) {100 * (best_from(f12, f12.thirds_avg) >= 20).mean():.0f}% | avg 12m {end_from(f12, f12.thirds_avg).mean():+.1f}% | all 3 filled {100 * (f12.thirds_filled == 3).mean():.0f}% | avg price {100 * (f12.thirds_avg.mean() - 1):+.1f}%")
print("\n4./5. PORTFOLIO: Rs 50 L, each HIGH buy gets a fixed slice, sell at +20% or after 12 months (or stop), 0.25% costs")
closes = {s: prices(f"n500/{s}.json") for s in HIGH.sym.unique()}
def simulate(slice_pct, stop=None, target=20, start="2015-01-01", label=""):
    cash, cap0 = 5_000_000.0, 5_000_000.0; pos = []; log = []; days = nifty.loc[start:].index
    sig = HIGH[HIGH.date >= start].sort_values("date"); si = 0; eq = []
    for d in days:
        while si < len(sig) and sig.iloc[si].date <= d:
            r = sig.iloc[si]; si += 1
            amt = min(cap0 * slice_pct / 100, cash)
            if amt > 1000: cash -= amt; pos.append(dict(sym=r.sym, px=closes[r.sym].asof(d), amt=amt * 0.99875, d0=d))
        keep = []
        for p in pos:
            px = closes[p["sym"]].asof(d); ret = px / p["px"] - 1; age = (d - p["d0"]).days
            if ret >= target / 100 or age >= 365 or (stop and ret <= -stop / 100):
                cash += p["amt"] * (1 + ret) * 0.99875; log.append(ret * 100)
            else: keep.append(p)
        pos = keep
        eq.append(cash + sum(p["amt"] * closes[p["sym"]].asof(d) / p["px"] for p in pos))
    eq = pd.Series(eq, index=days); yrs = (days[-1] - days[0]).days / 365.25; L = np.array(log)
    by = eq.resample("YE").last().pct_change().dropna() * 100
    print(f"  {label:44s} trades {len(L):3d} won {100 * (L > 0).mean():3.0f}% | CAGR {100 * ((eq.iloc[-1] / cap0) ** (1 / yrs) - 1):5.1f}% | max drawdown {100 * (eq / eq.cummax() - 1).min():6.1f}% | worst year {by.min():+5.1f}% | best year {by.max():+5.1f}% | years up {(by > 0).sum()}/{len(by)}")
for sl in (2, 5, 10): simulate(sl, label=f"{sl}% of capital per buy, sell at +20% or 12m")
simulate(5, stop=20, label="5% per buy, plus a -20% stop")
simulate(5, target=30, label="5% per buy, sell at +30% or 12m")
simulate(5, start="2021-12-01", label="5% per buy, last 5 years only")
E.to_pickle("/tmp/claude-0/-home-user-Finance-trading/55b9bd27-db66-5057-a572-3b66b87ba0f9/scratchpad/audit_events.pkl")
