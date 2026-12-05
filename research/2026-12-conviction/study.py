"""Conviction study (V2.24 research, plan item A). Research only: no orders, not used by the app.

Questions, each checked on two separate halves (2013-2019 and 2020-2026):
  1. Survivorship: how much do the odds fall when companies that collapsed are added back?
  2. Frequency: which rules give 5-10 separate buying chances a year, and how often do they work?
  3. Support: does a fall that holds above earlier lows do better than one making a new low?

Event: the first close at least X% below the stock's 1-year high, with no event for that stock
in the 6 months before. Buy at the NEXT day's close (no look-ahead). Trade rule: sell at +20%
or after 12 months, 0.25% total costs. Prices adjusted for dividends and splits (Yahoo).
Usage: python3 study.py DATA_DIR
"""
import json, os, sys
from collections import defaultdict
import numpy as np

D = sys.argv[1]
YEAR, HALF, GAP = 252, 126, 126
COST = 0.0025

def load(name):
    r = json.load(open(os.path.join(D, name + ".json")))
    ts = r.get("timestamp") or []
    q = r["indicators"]["quote"][0]
    adj = (r["indicators"].get("adjclose") or [{}])[0].get("adjclose") or q["close"]
    days = np.array(ts, dtype="datetime64[s]").astype("datetime64[D]")
    c = np.array([np.nan if v is None else v for v in adj], float)
    v = np.array([0 if x is None else x for x in q["volume"]], float)
    raw = np.array([np.nan if x is None else x for x in q["close"]], float)
    ok = ~np.isnan(c) & (c > 0)
    return days[ok], c[ok], v[ok], raw[ok]

nd, nc, _, _ = load("_NIFTY")
nhigh = np.array([nc[max(0, i - YEAR + 1): i + 1].max() for i in range(len(nc))])
nbelow = dict(zip(nd.tolist(), (1 - nc / nhigh) * 100))

meta = json.load(open(os.path.join(D, "_meta.json")))
names = [f[:-5] for f in os.listdir(D) if f.endswith(".json") and not f.startswith("_")]
stocks = {}
for n in names:
    d, c, v, raw = load(n)
    if len(c) > YEAR + 50: stocks[n] = (d, c, v, raw)

# Point-in-time size: each stock's median rupees traded over the prior year, ranked each Jan 1.
years = range(2013, 2027)
rank_by_year = {}
for y in years:
    t = np.datetime64(f"{y}-01-01")
    vals = {}
    for n, (d, c, v, raw) in stocks.items():
        m = (d < t) & (d >= t - np.timedelta64(365, "D"))
        if m.sum() > 150: vals[n] = float(np.median(raw[m] * v[m]))
    order = sorted(vals, key=lambda k: -vals[k])
    rank_by_year[y] = {k: i + 1 for i, k in enumerate(order)}

def swing_lows(c, end, look=2 * YEAR, w=10):
    lo = []
    for i in range(max(w, end - look), end - w):
        if c[i] == c[i - w: i + w + 1].min(): lo.append(c[i])
    return lo

events = []
for n, (d, c, v, raw) in stocks.items():
    high = np.array([c[max(0, i - YEAR + 1): i + 1].max() for i in range(len(c))])
    below = (1 - c / high) * 100
    last = -10**9
    for i in range(YEAR, len(c) - 1):
        if below[i] < 20 or i - last < GAP: continue
        day = d[i].item()
        if day.year < 2013 or day not in nbelow: continue
        last = i
        b, e = i + 1, min(i + 1 + YEAR, len(c) - 1)
        buy = c[b]; path = c[b: e + 1]
        hit20 = np.nonzero(path >= buy * 1.20)[0]
        sell_i = hit20[0] if len(hit20) else len(path) - 1
        ret = path[sell_i] / buy - 1 - COST
        # Did it fall another 20% before reaching +20%?
        dd_before = path[: sell_i + 1].min() / buy - 1
        full = (e - b) >= YEAR - 5 or n.startswith("X_")  # failed names: data end = outcome
        # Support: earlier 2-year swing lows below today's price; new 2-year low or not.
        lows = swing_lows(c, i)
        two_year_low = c[max(0, i - 2 * YEAR): i].min()
        under = [x for x in lows if x <= c[i]]
        near = min((c[i] / x - 1) * 100 for x in under) if under else None
        ma200w = c[max(0, i - 1000): i + 1].mean() if i >= 1000 else None
        back = np.nonzero(c[i:] >= high[i])[0]
        events.append(dict(back_day=None if not len(back) else d[i + back[0]].item(),
            name=n, failed=n.startswith("X_"), day=day, year=day.year, fall=below[i], market=nbelow[day],
            rank=rank_by_year.get(day.year, {}).get(n, 999), hit20=bool(len(hit20)), ret=ret,
            higher12=path[-1] > buy, more20=dd_before <= -0.20, full=full,
            new_low=bool(c[i] <= two_year_low), near_support=near, above_200w=None if ma200w is None else bool(c[i] >= ma200w),
        ))

# "Always recovered": every earlier fall of the stock was back at its old high BEFORE this day.
by_name = defaultdict(list)
for ev in events: by_name[ev["name"]].append(ev)

def show(title, rows, extra=""):
    print(f"\n### {title} {extra}")
    print("| Rule | Half | Buys | Buys/yr | Months with a buy /yr | +20% in 12m | Ended higher 12m | Fell 20% more first | Avg trade | Worst trade |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for label, sel in rows:
        for half, (a, b) in (("2013-19", (2013, 2019)), ("2020-26", (2020, 2026))):
            s = [e for e in sel if a <= e["year"] <= b and e["full"]]
            if not s: print(f"| {label} | {half} | 0 | | | | | | | |"); continue
            yrs = b - a + 1 if b < 2026 else 6.9
            months = len({(e["day"].year, e["day"].month) for e in s})
            p = lambda k: f"{100 * np.mean([e[k] for e in s]):.0f}%"
            print(f"| {label} | {half} | {len(s)} | {len(s) / yrs:.1f} | {months / yrs:.1f} | {p('hit20')} | {p('higher12')} | {p('more20')} | {100 * np.mean([e['ret'] for e in s]):+.1f}% | {100 * min(e['ret'] for e in s):+.0f}% |")

alive = [e for e in events if not e["failed"]]
withf = events
print("stocks", len(stocks), "failed with data", sum(1 for n in stocks if n.startswith("X_")), "events", len(events))

# 1. Survivorship
rows = []
for X, M in ((25, 15), (25, 10), (25, 0)):
    f = lambda e: e["fall"] >= X and e["market"] >= M
    rows += [(f"Fell {X}%+, Nifty {M}%+ down, today's members", [e for e in alive if f(e)]),
             (f"Fell {X}%+, Nifty {M}%+ down, + collapsed names", [e for e in withf if f(e)])]
show("1. Survivorship: today's members vs adding collapsed companies back", rows)
fx = [e for e in events if e["failed"]]
print(f"\nCollapsed names: {len({e['name'] for e in fx})} with events, {len(fx)} events; +20% {100*np.mean([e['hit20'] for e in fx]):.0f}%, avg trade {100*np.mean([e['ret'] for e in fx]):+.0f}%, worst {100*min(e['ret'] for e in fx):+.0f}%")

# 2. Frequency: rules that could give 5-10 buys a year (include collapsed names = honest)
rows = []
for top in (100, 200, 999):
    for X in (20, 25, 30):
        for M in (0, 5, 10, 15):
            sel = [e for e in withf if e["fall"] >= X and e["market"] >= M and e["rank"] <= top]
            rows.append((f"Top {top if top < 999 else 'all'} by trading, fell {X}%+, Nifty {M}%+ down", sel))
show("2. Frequency: how many buys a year, and how good", rows, "(collapsed names included)")

# 3. Support and resistance at the moment of the fall (collapsed names included)
rows = []
base = [e for e in withf if e["fall"] >= 25]
rows += [("Fell 25%+: new 2-year low", [e for e in base if e["new_low"]]),
         ("Fell 25%+: above its 2-year low", [e for e in base if not e["new_low"]]),
         ("Fell 25%+: within 5% above an earlier swing low", [e for e in base if e["near_support"] is not None and e["near_support"] <= 5]),
         ("Fell 25%+: no swing low within 5% below", [e for e in base if e["near_support"] is None or e["near_support"] > 5]),
         ("Fell 25%+: above 200-week average", [e for e in base if e["above_200w"] is True]),
         ("Fell 25%+: below 200-week average", [e for e in base if e["above_200w"] is False])]
show("3. Support: does holding above earlier lows help?", rows)
mk = [e for e in withf if e["fall"] >= 25 and e["market"] >= 10]
rows = [("Nifty 10%+ down, fell 25%+: new 2-year low", [e for e in mk if e["new_low"]]),
        ("Nifty 10%+ down, fell 25%+: above its 2-year low", [e for e in mk if not e["new_low"]]),
        ("Nifty 10%+ down, fell 25%+: above 200-week average", [e for e in mk if e["above_200w"] is True]),
        ("Nifty 10%+ down, fell 25%+: below 200-week average", [e for e in mk if e["above_200w"] is False])]
show("3b. Support inside market falls", rows)

# 4. "Always recovers": every earlier 20% fall got back to its old high (point in time:
# only falls that were back before this event count as back).
def always_back(e, need):
    prior = [p for p in by_name[e["name"]] if p["day"] < e["day"]]
    return len(prior) >= need and all(p["back_day"] is not None and p["back_day"] < e["day"] for p in prior)
def some_not_back(e, need):
    prior = [p for p in by_name[e["name"]] if p["day"] < e["day"]]
    return len(prior) >= need and not always_back(e, need)
rows = []
for top_n, M in ((200, 0), (200, 10), (999, 0), (999, 10)):
    top = [e for e in withf if e["rank"] <= top_n and e["fall"] >= 25 and e["market"] >= M]
    t = f"Top {top_n if top_n < 999 else 'all'}, Nifty {M}%+ down, fell 25%+"
    rows += [(f"{t}: 2+ earlier falls, all back to old high", [e for e in top if always_back(e, 2)]),
             (f"{t}: 2+ earlier falls, some never back", [e for e in top if some_not_back(e, 2)])]
show("4. Stocks that always came back from earlier falls", rows)
json.dump([{k: (str(v) if k in ("day", "back_day") else v) for k, v in e.items()} for e in events], open(os.path.join(D, "_events.json"), "w"), default=float)
