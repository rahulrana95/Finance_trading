"""Owner's rule: strong, steadily growing companies that fall 25%+ from a recent high recover
20-40% within 3-4 months. How often did that actually happen?

Fundamentals: Yahoo annual results FY2023-FY2026 (only 4 years exist on this source).
  quality = net profit positive every year, revenue and profit up at least 8% a year over the
            period, no year with revenue down 5%+ or profit down 10%+ ("not in a falling stage"),
            and for non-financial companies operating cash flow positive in 3+ years and
            debt below equity.
Prices: daily closes with dividends, 2014 to today. Event = first close 25% (or 30%, 40%)
below the highest close of the last 6, 12 or 18 months; buy at that close.
Success = closes 20% (or 30%, 40%) above the buy price within 63 / 84 trading days (3 / 4 months).

Two honest versions:
  A. Quality judged with TODAY's results, applied to past falls (2015-2026). This looks into the
     future (a company that later collapsed would fail today's filter), so it overstates success.
  B. Point in time: quality judged only with FY2023-FY2025 results (all published by June 2025),
     applied to falls from July 2025 to July 2026. No look-ahead, but only one year of falls.
Universe is today's Nifty 500 members, so companies that failed and left are missing.
Research only. Run from a folder holding n500/*.json, fund/*.json, lists/n500.csv, data/NIFTY.json.
"""
import csv, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")

def prices(path):
    r = json.load(open(path))["chart"]["result"][0]; q = r["indicators"]["quote"][0]
    adj = r["indicators"].get("adjclose", [{}])[0].get("adjclose") or q["close"]
    s = pd.Series(adj, index=pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert("Asia/Kolkata").normalize().tz_localize(None)).dropna()
    return s[~s.index.duplicated()]
def fundamentals(sym):
    out = {}
    for r in json.load(open(f"fund/{sym}.json"))["timeseries"]["result"]:
        t = r["meta"]["type"][0]
        out[t] = {x["asOfDate"][:4]: x["reportedValue"]["raw"] for x in (r.get(t) or []) if x}
    return out
def cagr(a, b, years): return (b / a) ** (1 / years) - 1 if a and b and a > 0 and b > 0 else -1
def quality(f, years, financial):
    """(passes, reasons it failed) using only the fiscal years given."""
    rev = [f.get("annualTotalRevenue", {}).get(y) for y in years]; prof = [f.get("annualNetIncome", {}).get(y) for y in years]
    why = []
    if None in rev or None in prof: return False, ["missing results"]
    n = len(years) - 1
    if min(prof) <= 0: why.append("a loss year")
    if cagr(rev[0], rev[-1], n) < 0.08: why.append("revenue growth under 8%/yr")
    if cagr(prof[0], prof[-1], n) < 0.08: why.append("profit growth under 8%/yr")
    if any(b < a * 0.95 for a, b in zip(rev, rev[1:])): why.append("revenue fell 5%+ in a year")
    if any(b < a * 0.90 for a, b in zip(prof, prof[1:])): why.append("profit fell 10%+ in a year")
    if not financial:
        ocf = [f.get("annualOperatingCashFlow", {}).get(y) for y in years]
        if sum(1 for x in ocf if x is not None and x > 0) < len(years) - 1: why.append("weak operating cash flow")
        debt, eq = f.get("annualTotalDebt", {}).get(years[-1]), f.get("annualStockholdersEquity", {}).get(years[-1])
        if debt is not None and eq and debt > eq: why.append("debt above equity")
    return not why, why

meta = {r["Symbol"].strip(): r for r in csv.DictReader(open("lists/n500.csv"))}
nifty = prices("data/NIFTY.json"); nf_depth = (1 - nifty / nifty.rolling(252, min_periods=120).max()) * 100
NOW_YEARS, PIT_YEARS = ["2023", "2024", "2025", "2026"], ["2023", "2024", "2025"]
Q, fails = {}, {}
for s, r in meta.items():
    try: f = fundamentals(s)
    except Exception: continue
    fin = r["Industry"].strip() == "Financial Services"
    Q[s] = (quality(f, NOW_YEARS, fin), quality(f, PIT_YEARS, fin))
    for w in Q[s][0][1]: fails[w] = fails.get(w, 0) + 1
good_now = {s for s, (a, _) in Q.items() if a[0]}; good_pit = {s for s, (_, b) in Q.items() if b[0]}
print(f"Fundamentals for {len(Q)} stocks. Pass today's quality filter (FY23-FY26): {len(good_now)}. Pass on FY23-FY25 only: {len(good_pit)}.")
print("  most common reasons to fail:", dict(sorted(fails.items(), key=lambda x: -x[1])))

WINDOWS = {"6 months": 126, "1 year": 252, "18 months": 378}
rows = []
for s in meta:
    try: c = prices(f"n500/{s}.json")
    except Exception: continue
    v = c.values; n = len(v); idx = c.index
    for wname, w in WINDOWS.items():
        hi = c.rolling(w, min_periods=min(w, 120)).max().values
        for X in (25, 30, 40):
            armed, last = True, -999
            for t in range(252, n):
                depth = (1 - v[t] / hi[t]) * 100
                if depth <= 10 or t - last > 252: armed = True
                if not (armed and depth >= X): continue
                armed, last = False, t
                if t + 63 >= n: continue
                f3, f4 = v[t + 1:t + 64] / v[t], v[t + 1:t + 85] / v[t] if t + 84 < n else None
                mk = nf_depth.get(idx[t], np.nan)
                rows.append(dict(sym=s, date=idx[t], window=wname, X=X, depth=depth, mkt="deep" if mk >= 15 else "down" if mk >= 10 else "fine",
                                 q_now=s in good_now, q_pit=s in good_pit,
                                 g3=(f3.max() - 1) * 100, g4=(f4.max() - 1) * 100 if f4 is not None else np.nan, low4=(f4.min() - 1) * 100 if f4 is not None else np.nan,
                                 end4=(f4[-1] - 1) * 100 if f4 is not None else np.nan))
E = pd.DataFrame(rows)
def line(g):
    h = g.dropna(subset=["g4"])
    if len(h) < 8: return f"n={len(h):4d}  too few"
    return (f"n={len(h):4d} | in 3 months: +20% {100 * (g.g3 >= 20).mean():3.0f}% | in 4 months: +20% {100 * (h.g4 >= 20).mean():3.0f}%  +30% {100 * (h.g4 >= 30).mean():3.0f}%  +40% {100 * (h.g4 >= 40).mean():3.0f}%"
            f"  higher after 4m {100 * (h.end4 > 0).mean():3.0f}%  fell 15% more first {100 * (h.low4 <= -15).mean():3.0f}%  avg after 4m {h.end4.mean():+5.1f}%")
B = E[(E.window == "1 year") & (E.X == 25)]
print("\nA. Fell 25% from the 1-year high (2015-2026). Quality = TODAY's results, so this flatters quality stocks")
for nm, g in (("all stocks", B), ("quality stocks", B[B.q_now]), ("not quality", B[~B.q_now])): print(f"  {nm:34s} {line(g)}")
print("\n   quality stocks, by how far the whole market was down that day")
for m, lab in (("deep", "Nifty 15%+ down"), ("down", "Nifty 10-15% down"), ("fine", "Nifty under 10% down")): print(f"  {lab:34s} {line(B[B.q_now & (B.mkt == m)])}")
print("\n   quality stocks, by period")
for lo, hi_ in ((2015, 2020), (2021, 2026)): print(f"  {lo}-{hi_:<29d} {line(B[B.q_now & (B.date.dt.year >= lo) & (B.date.dt.year <= hi_)])}")
print("\n   quality stocks, by window for the high, and by fall size")
for wname in WINDOWS:
    for X in (25, 30, 40): print(f"  {wname:9s} high, fell {X}%+ {'':12s} {line(E[(E.window == wname) & (E.X == X) & E.q_now])}")
print("\n   quality stocks, fell 30%+ from the 1-year high AND Nifty 15%+ down")
print(f"  {'':34s} {line(E[(E.window == '1 year') & (E.X == 30) & E.q_now & (E.mkt == 'deep')])}")
P = B[(B.date >= "2025-07-01") & (B.date <= "2026-08-31")]
print("\nB. POINT IN TIME: falls Jul 2025 - Aug 2026, quality judged only on FY2023-FY2025 results (no look-ahead)")
for nm, g in (("all stocks", P), ("quality (FY23-25)", P[P.q_pit]), ("not quality", P[~P.q_pit])): print(f"  {nm:34s} {line(g)}")
print("  market state of those falls:", P.mkt.value_counts().to_dict())
W = B[B.q_now].dropna(subset=["end4"]).nsmallest(8, "end4")
print("\nC. Worst quality-stock falls (4 months later):"); print(W[["sym", "date", "depth", "mkt", "g4", "low4", "end4"]].round(1).to_string(index=False))
E.to_pickle("/tmp/claude-0/-home-user-Finance-trading/55b9bd27-db66-5057-a572-3b66b87ba0f9/scratchpad/qdips.pkl")
