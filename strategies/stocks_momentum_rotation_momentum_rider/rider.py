"""Momentum Rider's rules in plain Python (no pandas), shared by signal.py and the Koshava app.

Prices: Yahoo daily close and volume for the stocks in universe.json and Nifty 50, about two
years, cached in data/ next to this file (git-ignored). refresh_async() downloads them in a
background thread so a web request never waits for 500 downloads.
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import logging
import statistics
import threading
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
UNIVERSE = HERE / "universe.json"
NIFTY = "^NSEI"
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))

POOL, TOP, KEEP_ZONE, PER_INDUSTRY = 200, 20, 40, 2
STOCK_SHARE = 0.5  # half the capital in stocks, half in a liquid fund
MOM_SKIP, MOM_LOOK, TREND_DAYS, LIQ_DAYS = 21, 126, 200, 252
MAX_HOLD = 126
SELL_AFTER = MAX_HOLD - 21  # checked monthly: sell at the last check before 6 months
STALE_DAYS = 4  # last close older than this (calendar days): no new buys
REFRESH_HOURS = 12
DEFAULT_CAPITAL = 2_000_000
YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/{}?range=2y&interval=1d"

log = logging.getLogger(__name__)
_lock = threading.Lock()
_running = threading.Event()


@dataclass(frozen=True)
class Series:
    days: list[dt.date]
    closes: list[float]
    values: list[float]  # close x volume


@dataclass
class Plan:
    day: dt.date
    market_up: bool
    stale: bool
    nifty: float
    nifty_200d: float
    rebalance_day: bool
    next_rebalance: dt.date
    top: list[dict] = field(default_factory=list)
    sells: list[tuple[str, str]] = field(default_factory=list)
    keeps: list[tuple[str, str]] = field(default_factory=list)
    buys: list[tuple[str, str]] = field(default_factory=list)


def universe() -> dict[str, str]:
    return {r["symbol"]: r["industry"] for r in json.loads(UNIVERSE.read_text())}


def _path(symbol: str) -> Path:
    return DATA / f"{symbol.replace('^', '_')}.csv"


def fetch(symbol: str) -> bool:
    ticker = symbol if symbol.startswith("^") else f"{symbol}.NS"
    url = YAHOO.format(urllib.parse.quote(ticker))
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})  # noqa: S310
            with urllib.request.urlopen(req, timeout=20) as r:  # noqa: S310 - fixed https host
                res = json.load(r)["chart"]["result"][0]
            q = res["indicators"]["quote"][0]
            rows = [
                (dt.datetime.fromtimestamp(ts, IST).date().isoformat(), c, v or 0)
                for ts, c, v in zip(res["timestamp"], q["close"], q["volume"], strict=True)
                if c
            ]
            tmp = _path(symbol).with_suffix(".tmp")
            with tmp.open("w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["day", "close", "volume"])
                w.writerows(rows)
            tmp.replace(_path(symbol))
            return True
        except Exception:  # noqa: BLE001 - any network or format error: retry, then skip
            time.sleep(1 + 2 * attempt)
    return False


def refresh() -> int:
    """Download every stock and Nifty now. Returns how many failed."""
    DATA.mkdir(exist_ok=True)
    syms = [*universe(), NIFTY]
    with ThreadPoolExecutor(6) as ex:
        ok = list(ex.map(fetch, syms))
    return ok.count(False)


def needs_refresh(now: float | None = None) -> bool:
    p = _path(NIFTY)
    return not p.exists() or (now or time.time()) - p.stat().st_mtime > REFRESH_HOURS * 3600


def refresh_async() -> bool:
    """Start a background download if the cache is old and none is running."""
    with _lock:
        if _running.is_set() or not needs_refresh():
            return False
        _running.set()

    def work() -> None:
        try:
            failed = refresh()
            log.info("momentum rider refresh done, %d failed", failed)
        finally:
            _running.clear()

    threading.Thread(target=work, name="momentum-rider-refresh", daemon=True).start()
    return True


def load(symbol: str) -> Series | None:
    p = _path(symbol)
    if not p.exists():
        return None
    days, closes, values = [], [], []
    with p.open() as f:
        for r in csv.DictReader(f):
            c = float(r["close"])
            days.append(dt.date.fromisoformat(r["day"]))
            closes.append(c)
            values.append(c * float(r["volume"]))
    return Series(days, closes, values) if days else None


def cut(s: Series, day: dt.date) -> Series:
    n = sum(1 for d in s.days if d <= day)
    return Series(s.days[:n], s.closes[:n], s.values[:n])


def is_month_end(day: dt.date) -> bool:
    """Last weekday of the month (an exchange holiday on that day is not known here)."""
    nxt = day + dt.timedelta(days=1)
    while nxt.weekday() >= 5:  # noqa: PLR2004 - Saturday
        nxt += dt.timedelta(days=1)
    return nxt.month != day.month


def next_month_end(day: dt.date) -> dt.date:
    d = day
    while not is_month_end(d) or d.weekday() >= 5:  # noqa: PLR2004
        d += dt.timedelta(days=1)
    return d


def plan(stocks: dict[str, Series], nifty: Series, info: dict[str, str], *,
         today: dt.date, holdings: dict[str, dt.date] | None = None,
         capital: float = DEFAULT_CAPITAL) -> Plan:
    """The whole decision at the latest close on or before `today`. Pure: same inputs, same answer."""
    holdings = holdings or {}
    nifty = cut(nifty, today)
    day = nifty.days[-1]
    trend = statistics.fmean(nifty.closes[-TREND_DAYS:])
    market_up = len(nifty.closes) >= TREND_DAYS and nifty.closes[-1] > trend
    stale = (today - day).days > STALE_DAYS
    liquid: dict[str, float] = {}
    score: dict[str, float] = {}
    last: dict[str, float] = {}
    for sym, s in stocks.items():
        s = cut(s, day)
        if len(s.closes) <= MOM_LOOK or s.days[-1] != day:
            continue
        liquid[sym] = statistics.median(s.values[-LIQ_DAYS:])
        score[sym] = s.closes[-1 - MOM_SKIP] / s.closes[-1 - MOM_LOOK] - 1
        last[sym] = s.closes[-1]
    pool = sorted(liquid, key=liquid.__getitem__, reverse=True)[:POOL]
    ranked = sorted(pool, key=score.__getitem__, reverse=True)
    rank = {s: i + 1 for i, s in enumerate(ranked)}
    per_stock = capital * STOCK_SHARE / TOP
    p = Plan(day, market_up, stale, nifty.closes[-1], trend, is_month_end(day), next_month_end(day))

    def held_days(sym: str) -> int:
        return sum(1 for d in nifty.days if d > holdings[sym])

    for sym in sorted(holdings):
        if not market_up:
            p.sells.append((sym, f"Nifty {nifty.closes[-1]:,.0f} is below its 200-day average {trend:,.0f}"))
        elif rank.get(sym, 999) > KEEP_ZONE:
            p.sells.append((sym, f"rank {rank.get(sym, 'not in pool')}, outside the top {KEEP_ZONE}"))
        elif held_days(sym) >= SELL_AFTER:
            p.sells.append((sym, f"held {held_days(sym)} trading days; would pass 6 months before the next check"))
        else:
            p.keeps.append((sym, f"rank {rank[sym]}"))
    kept = {s for s, _ in p.keeps}
    per: dict[str, int] = {}
    for s in kept:
        per[info[s]] = per.get(info[s], 0) + 1
    chosen: list[str] = sorted(kept, key=rank.__getitem__)
    for sym in ranked:
        if len(chosen) >= TOP:
            break
        if sym in kept or per.get(info[sym], 0) >= PER_INDUSTRY:
            continue
        if sym in holdings and held_days(sym) >= SELL_AFTER and rank[sym] > TOP:
            continue
        chosen.append(sym)
        per[info[sym]] = per.get(info[sym], 0) + 1
        if market_up and not stale:
            p.buys.append((sym, f"rank {rank[sym]}, 6-1 month return {100 * score[sym]:+.1f}%"))
    p.top = [
        {"symbol": s, "industry": info[s], "rank": rank[s],
         "momentumPct": round(100 * score[s], 1), "price": round(last[s], 2),
         "shares": int(per_stock // last[s]), "held": s in kept}
        for s in sorted(chosen, key=rank.__getitem__)
    ]
    return p


def load_all() -> tuple[dict[str, Series], Series | None, dict[str, str]]:
    info = universe()
    stocks = {s: x for s in info if (x := load(s)) is not None}
    return stocks, load(NIFTY), info
