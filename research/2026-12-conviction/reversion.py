"""Reversion timing, volume and upside potential (V2.24 research). Research only, no orders.

After a stock falls 25%+ from its 1-year high (same events as study.py), compare buying at once
with waiting up to 60 trading days for a turn:
  bounce   close 5%+ above the lowest close since the fall
  ma20     close back above the 20-day average after a new low
  climax   a selling-climax day (down 4%+ on 3x the 50-day volume), then a close above that day's
           close within 10 days
  dryup    5-day average volume below 0.7x the 50-day average while within 5% of the low,
           then a close 3% above the low
Buy at the next close after the trigger; sell at +20% or after 12 months; 0.25% costs.
Potential: by room to the old high, how far did the stock rise within 12 months, and how
often did it get all the way back? Usage: python3 reversion.py DATA_DIR
"""
import json, os, sys
import numpy as np
D = sys.argv[1]; YEAR, GAP, WAIT, COST = 252, 126, 60, 0.0025

def load(name):
    r = json.load(open(os.path.join(D, name + ".json")))
    q = r["indicators"]["quote"][0]
    adj = (r["indicators"].get("adjclose") or [{}])[0].get("adjclose") or q["close"]
    d = np.array(r.get("timestamp") or [], dtype="datetime64[s]").astype("datetime64[D]")
    c = np.array([np.nan if v is None else v for v in adj], float)
    v = np.array([0 if x is None else x for x in q["volume"]], float)
    ok = ~np.isnan(c) & (c > 0)
    return d[ok], c[ok], v[ok]

nd, nc, _ = load("_NIFTY")
nh = np.array([nc[max(0, i - YEAR + 1): i + 1].max() for i in range(len(nc))])
nbelow = dict(zip(nd.tolist(), (1 - nc / nh) * 100))

def trade(c, b):
    e = min(b + YEAR, len(c) - 1); path = c[b: e + 1]; buy = c[b]
    hit = np.nonzero(path >= buy * 1.2)[0]; s = hit[0] if len(hit) else len(path) - 1
    return dict(hit20=bool(len(hit)), ret=path[s] / buy - 1 - COST, more20=path[: s + 1].min() / buy <= 0.8,
                full=(e - b) >= YEAR - 5, maxrise=path.max() / buy - 1)

rows = []
for f in os.listdir(D):
    if not f.endswith(".json") or f.startswith("_"): continue
    d, c, v = load(f[:-5])
    if len(c) < YEAR + 100: continue
    high = np.array([c[max(0, i - YEAR + 1): i + 1].max() for i in range(len(c))])
    ma20 = np.convolve(c, np.ones(20) / 20, "full")[: len(c)]
    v50 = np.array([v[max(0, i - 50): i].mean() if i else 0 for i in range(len(v))])
    v5 = np.convolve(v, np.ones(5) / 5, "full")[: len(v)]
    last = -10**9
    for i in range(YEAR, len(c) - 2):
        below = (1 - c[i] / high[i]) * 100
        if below < 25 or i - last < GAP: continue
        day = d[i].item()
        if day.year < 2013 or day not in nbelow: continue
        last = i
        ev = dict(name=f[:-5], year=day.year, market=nbelow[day], room=high[i] / c[i] - 1, now=trade(c, i + 1))
        low = c[i]; climax = None; trig = {}
        for j in range(i + 1, min(i + 1 + WAIT, len(c) - 2)):
            new_low = c[j] < low
            low = min(low, c[j])
            if "bounce" not in trig and c[j] >= low * 1.05: trig["bounce"] = j
            if "ma20" not in trig and c[j] > ma20[j] and low < c[i]: trig["ma20"] = j
            if v50[j] and v[j] >= 3 * v50[j] and c[j] / c[j - 1] <= 0.96: climax = j
            if "climax" not in trig and climax is not None and j - climax <= 10 and j > climax and c[j] > c[climax]: trig["climax"] = j
            if "dryup" not in trig and v50[j] and v5[j] < 0.7 * v50[j] and c[j] >= low * 1.03 and c[j - 1] <= low * 1.05: trig["dryup"] = j
        for k in ("bounce", "ma20", "climax", "dryup"):
            ev[k] = trade(c, trig[k] + 1) | {"price_vs_now": c[trig[k] + 1] / c[i + 1] - 1} if k in trig else None
        rows.append(ev)

def table(title, sel):
    print(f"\n### {title}\n| Entry | Half | Fired | +20% in 12m | Fell 20% more first | Avg trade | Worst | Price vs buying at once |\n|---|---|---|---|---|---|---|---|")
    for k in ("now", "bounce", "ma20", "climax", "dryup"):
        for a, b in ((2013, 2019), (2020, 2026)):
            s = [e for e in sel if a <= e["year"] <= b and e["now"]["full"]]
            t = [e[k] for e in s if e[k] and e[k]["full"]]
            if not t: print(f"| {k} | {a}-{str(b)[2:]} | 0 | | | | | |"); continue
            pv = "" if k == "now" else f"{100*np.median([x['price_vs_now'] for x in t]):+.1f}%"
            print(f"| {k} | {a}-{str(b)[2:]} | {100*len(t)/len(s):.0f}% | {100*np.mean([x['hit20'] for x in t]):.0f}% | {100*np.mean([x['more20'] for x in t]):.0f}% | {100*np.mean([x['ret'] for x in t]):+.1f}% | {100*min(x['ret'] for x in t):+.0f}% | {pv} |")

table("Stock fell alone (Nifty under 5% down)", [e for e in rows if e["market"] < 5])
table("Market down (Nifty 10%+ down)", [e for e in rows if e["market"] >= 10])

print("\n### Potential: room to the old high vs what happened (bought at once, 12 months)")
print("| Room to old high | Market | Falls | Median best rise | Best rise reached 3/4 of the room | Got all the way back | Median 12-month result |\n|---|---|---|---|---|---|---|")
for lo, hi in ((0.33, 0.5), (0.5, 0.75), (0.75, 1.5), (1.5, 99)):
    for mlabel, mf in (("alone", lambda m: m < 5), ("down 10%+", lambda m: m >= 10)):
        s = [e for e in rows if lo <= e["room"] < hi and mf(e["market"]) and e["now"]["full"]]
        if not s: continue
        mr = np.array([e["now"]["maxrise"] for e in s]); room = np.array([e["room"] for e in s])
        print(f"| {100*lo:.0f}-{'' if hi > 50 else f'{100*hi:.0f}'}% | {mlabel} | {len(s)} | +{100*np.median(mr):.0f}% | {100*np.mean(mr >= 0.75*room):.0f}% | {100*np.mean(mr >= room):.0f}% | {100*np.median([e['now']['ret'] for e in s]):+.0f}% |")
