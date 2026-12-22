"""Trend Rider rules with the nearest MONTHLY expiry, on five indices."""
import sys, importlib.util
from pathlib import Path
spec = importlib.util.spec_from_file_location("isearch", str(Path(__file__).resolve().parent / "search.py"))
M = importlib.util.module_from_spec(spec); sys.modules["isearch"] = M; spec.loader.exec_module(M)
caches = [Path(a) for a in sys.argv[1:]]
nifty_spot = M.Index(caches, "NIFTY", {}, fixed_points=200).spot

def monthly_only(ix):
    exps = {c.expiry for bars in ix.opts.values() for c in bars}
    last = {}
    for e in exps: last[(e.year, e.month)] = max(last.get((e.year, e.month), e), e)
    keep = set(last.values())
    ix.opts = {d: {c: b for c, b in bars.items() if c.expiry in keep} for d, bars in ix.opts.items()}

def run(ix, dist, min_dte):
    ix.memo = {}
    rows, busy = [], None
    for i, day in enumerate(ix.days):
        e = ix.ev[i]
        if not e or (busy and day < busy): continue
        if e["up"]["ema|macd"] and e["filt"]["up"]["ret20"]:
            if day not in ix.opts: continue
            bars = {c: b for c, b in ix.opts[day].items() if (c.expiry - day).days >= min_dte}
            if not bars: continue
            saved = ix.opts[day]; ix.opts[day] = bars
            t = ix._trade(day, True, dist); ix.opts[day] = saved
            if t: t["dte"] = (t["exp"] - day).days; rows.append(t); busy = t["exp"]
    return rows

for sym in ["NIFTY", "BANKNIFTY", "FINNIFTY", "MIDCPNIFTY", "SENSEX"]:
    ix = M.Index(caches, sym, nifty_spot, fixed_points=200 if sym == "NIFTY" else None)
    if sym == "NIFTY": ix.nifty = ix.spot
    yrs = ix.years
    weekly = run(ix, 1.0, 1)
    monthly_only(ix)
    print(f"\n=== {sym} {yrs[0]}-{yrs[-1]} ===  " + "  ".join(f"{y}" for y in yrs))
    def line(name, r):
        sc = M.score(r, yrs)
        dte = sum(t["dte"] for t in r) / len(r) if r else 0
        cr = sum(t["credit"] / t["short"] * 100 for t in r) / len(r) if r else 0
        print(f"{name:<34}" + " ".join(f"{v:+6.1f}" for v in sc["years"].values()) +
              f" | avg {sc['avg']:+6.1f}% | lose yrs {sc['losing']} | {sc['n']:>3} tr {sc['won']:>3} won | worst Rs {sc['worst']/1e5:6.1f} L | avg {dte:4.1f} days, credit {cr:.2f}% of spot")
    line("nearest expiry (as tested), 1%", weekly)
    for dist in (1.0, 2.0, 3.0):
        line(f"monthly, {dist:.0f}% away", run(ix, dist, 1))
    line("monthly, 2% away, >=14 days", run(ix, 2.0, 14))
