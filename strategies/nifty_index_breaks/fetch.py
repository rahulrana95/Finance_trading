"""Download Nifty 50 (^NSEI, from 2007) and India VIX (^INDIAVIX, from 2008) daily bars from
Yahoo into data/ (git-ignored). Used by study.py (T4.36)."""

import csv
import datetime as dt
import json
import urllib.request
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))

if __name__ == "__main__":
    DATA.mkdir(exist_ok=True)
    for sym, name in (("%5ENSEI", "nifty"), ("%5EINDIAVIX", "vix")):
        url = (f"https://query2.finance.yahoo.com/v8/finance/chart/{sym}"
               f"?period1=0&period2={int(dt.datetime.now().timestamp())}&interval=1d")
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        j = json.load(urllib.request.urlopen(req, timeout=30))["chart"]["result"][0]
        q = j["indicators"]["quote"][0]
        with (DATA / f"{name}.csv").open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["day", "open", "high", "low", "close"])
            for i, t in enumerate(j["timestamp"]):
                v = [q[k][i] for k in ("open", "high", "low", "close")]
                if None not in v and v[3] > 0:
                    w.writerow([dt.datetime.fromtimestamp(t, IST).date(), *(round(x, 2) for x in v)])
        print(name, "saved")
