import csv, json, sys, time, urllib.request, datetime as dt
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
D = Path(sys.argv[1])
syms = [r["Symbol"] for r in csv.DictReader(open(D / "n100.csv"))] + ["^NSEI"]
p1 = int(dt.datetime(2013, 1, 1).timestamp()); p2 = int(dt.datetime(2026, 12, 20).timestamp())
ist = dt.timezone(dt.timedelta(hours=5, minutes=30))
def get(s):
    out = D / "px" / f"{s.replace('^','_')}.csv"
    if out.exists(): return s, "cached"
    t = s if s.startswith("^") else s + ".NS"
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(t)}?period1={p1}&period2={p2}&interval=1d&events=div,split"
    for k in range(4):
        try:
            j = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30))
            r = j["chart"]["result"][0]
            adj = r["indicators"].get("adjclose", [{}])[0].get("adjclose") or r["indicators"]["quote"][0]["close"]
            rows = [(dt.datetime.fromtimestamp(ts, ist).date(), a) for ts, a in zip(r["timestamp"], adj) if a]
            out.write_text("day,adj\n" + "".join(f"{d},{a:.4f}\n" for d, a in rows))
            return s, len(rows)
        except Exception as e:
            err = e; time.sleep(2 + 3 * k)
    return s, f"fail {err}"
import urllib.parse
with ThreadPoolExecutor(4) as ex:
    res = list(ex.map(get, syms))
print([r for r in res if not isinstance(r[1], int) or r[1] < 2500])
print(len(res), "done")
