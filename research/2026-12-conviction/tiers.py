"""Year-by-year view of candidate rules (reads _events.json written by study.py).
Usage: python3 tiers.py DATA_DIR"""
import json, os, sys
from collections import defaultdict
ev = json.load(open(os.path.join(sys.argv[1], "_events.json")))
RULES = {
    "A: Nifty 15%+ down, fell 25%+ (today's rule, all sizes)": lambda e: e["market"] >= 15 and e["fall"] >= 25,
    "B: top 100, Nifty 10%+ down, fell 30%+": lambda e: e["rank"] <= 100 and e["market"] >= 10 and e["fall"] >= 30,
    "C: top 100, Nifty 10%+ down, fell 25%+": lambda e: e["rank"] <= 100 and e["market"] >= 10 and e["fall"] >= 25,
    "D: top 100, Nifty 5%+ down, fell 30%+": lambda e: e["rank"] <= 100 and e["market"] >= 5 and e["fall"] >= 30,
}
for name, f in RULES.items():
    s = [e for e in ev if f(e) and e["full"]]
    by = defaultdict(list)
    for e in s: by[e["year"]].append(e)
    print(f"\n### {name}\n| Year | Buys | Months | +20% in 12m | Avg trade | Worst |\n|---|---|---|---|---|---|")
    for y in range(2013, 2027):
        g = by.get(y, [])
        if not g: print(f"| {y} | 0 | | | | |"); continue
        m = len({e["day"][:7] for e in g})
        print(f"| {y} | {len(g)} | {m} | {100*sum(e['hit20'] for e in g)/len(g):.0f}% | {100*sum(e['ret'] for e in g)/len(g):+.0f}% | {100*min(e['ret'] for e in g):+.0f}% |")
    yrs = sum(1 for y in range(2013, 2026) if by.get(y))
    print(f"Years with any buy (2013-2025): {yrs} of 13; worst names: " + ", ".join(f"{e['name']} {e['day'][:7]} {100*e['ret']:+.0f}%" for e in sorted(s, key=lambda e: e['ret'])[:4]))
