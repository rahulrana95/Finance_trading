"""Variants aimed at: at least 10% a year, few losing periods, small falls (2015-2026)."""

import pandas as pd

import backtest as b

n = b.nifty["2015":]
rows = {"Nifty 50": b.stats(n / n.iloc[0])}
curves = {}
for pool in (100, 200):
    for steady in (False, True):
        name = f"pool {pool}, top 20, {'steady-riser score' if steady else 'plain momentum'}, filter"
        curves[name] = b.run(20, True, pool_size=pool, steady=steady)
        rows[name] = b.stats(curves[name])
for name in list(curves):
    for share in (0.7, 0.5):
        rows[f"{int(share * 100)}% in [{name}] + rest in liquid fund"] = b.stats(b.blend(curves[name], share))
t = pd.DataFrame(rows).T
print(t.to_markdown(floatfmt=".1f"))
best = "pool 100, top 20, steady-riser score, filter"
eq = curves[best]
print(f"\nYear by year: {best}")
print(((eq.groupby(eq.index.year).last() / eq.groupby(eq.index.year).first() - 1) * 100).round(1).to_markdown())
