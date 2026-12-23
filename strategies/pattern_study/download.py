"""Daily OHLCV (split- and dividend-adjusted) for the Nifty 500 and Nifty from Yahoo.

Usage: python3 download.py  -> data/stocks/ohlc/<SYMBOL>.csv (git-ignored)
"""

import json
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "stocks" / "ohlc"
SEED = ROOT / "v2" / "backend" / "src" / "steady" / "seeds" / "nifty500.json"
IST = timezone(timedelta(hours=5, minutes=30))
P1, P2 = int(datetime(2013, 1, 1, tzinfo=UTC).timestamp()), int(datetime.now(UTC).timestamp())


def get(symbol: str, force: bool = False) -> tuple[str, object]:
    out = OUT / f"{symbol.replace('^', '_')}.csv"
    if out.exists() and not force:
        return symbol, "cached"
    ticker = symbol if symbol.startswith("^") else symbol + ".NS"
    url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(ticker)}"
           f"?period1={P1}&period2={P2}&interval=1d&events=div,split")
    err: Exception | None = None
    for k in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            r = json.load(urllib.request.urlopen(req, timeout=30))["chart"]["result"][0]
            q = r["indicators"]["quote"][0]
            adj = (r["indicators"].get("adjclose") or [{}])[0].get("adjclose") or q["close"]
            rows = []
            for i, ts in enumerate(r["timestamp"]):
                o, h, lo, c, v, a = q["open"][i], q["high"][i], q["low"][i], q["close"][i], q["volume"][i], adj[i]
                if None in (o, h, lo, c, a) or c <= 0:
                    continue
                f = a / c  # scale OHLC by the adjustment factor
                rows.append(f"{datetime.fromtimestamp(ts, IST).date()},{o*f:.4f},{h*f:.4f},{lo*f:.4f},{a:.4f},{v or 0}\n")
            out.write_text("day,open,high,low,close,volume\n" + "".join(rows))
            return symbol, len(rows)
        except Exception as e:  # noqa: BLE001 - retry any network or format error
            err = e
            time.sleep(2 + 3 * k)
    return symbol, f"fail {err}"


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    syms = [r["symbol"] for r in json.loads(SEED.read_text())] + ["^NSEI"]
    with ThreadPoolExecutor(6) as ex:
        res = list(ex.map(get, syms))
    print("failed:", [r for r in res if not isinstance(r[1], int) and r[1] != "cached"])
    print(len(res), "symbols")
