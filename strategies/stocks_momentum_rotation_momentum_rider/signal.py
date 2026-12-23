"""Momentum Rider (Nifty 500 momentum rotation): this month's buy, sell and keep list.

Run after 15:30 IST on the last trading day of the month, from the repo root:
    python3 strategies/stocks_momentum_rotation_momentum_rider/signal.py
    python3 strategies/stocks_momentum_rotation_momentum_rider/signal.py --capital 2000000 --holdings my.csv
    python3 strategies/stocks_momentum_rotation_momentum_rider/signal.py --offline --day 2024-06-28

It only suggests. It sends no orders. Every live run adds one line per action to
logs/signal_log.csv (append-only).

THE RULES (fixed; nothing random, nothing tuned to the test years)
  1. Universe: the 200 Nifty 500 stocks with the highest median daily traded value over the
     past year.
  2. Score: return over the last 6 months, skipping the most recent month
     (close 21 trading days ago / close 126 trading days ago - 1).
  3. Market switch: invest only while Nifty 50 closes above its 200-day average.
     Below it: sell everything, all money in a liquid fund.
  4. Hold the top 20 by score, at most 2 per industry, equal weight. Only half the capital
     goes to stocks (2.5% each); the other half stays in a liquid fund.
  5. Sell a stock when it leaves the top 40, or at the last monthly check before it has
     been held 6 months (105+ trading days). It may be bought again if still in the top 20.
  6. Trade at the next morning's open with limit orders (delivery, no intraday).
  7. NO NEW BUYS when the data is stale (last close older than 5 days). Sells still allowed.

Backtest 2015-2026 (strategies/momentum_rotation, costs included): 13.1% a year, worst fall
-10.7%, 11 of 12 years up, on the 200-stock pool; 8.5% a year with a -9% worst fall on the
100 largest. The list is today's Nifty 500 (survivorship bias), so expect about 10% a year
with falls near -10%. Not a guarantee. Paper first for 8 weeks (AGENTS.md section 3);
within AGENTS.md section 10 (Nifty 500, delivery, long only, <=5% a stock, <=2 an industry).
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import importlib.util
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OHLC = ROOT / "data" / "stocks" / "ohlc"
SEED = ROOT / "v2" / "backend" / "src" / "steady" / "seeds" / "nifty500.json"
LOG = HERE / "logs" / "signal_log.csv"

POOL, TOP, KEEP_ZONE, PER_INDUSTRY = 200, 20, 40, 2
STOCK_SHARE = 0.5
MOM_SKIP, MOM_LOOK, MAX_HOLD, TREND_DAYS = 21, 126, 126, 200
SELL_AFTER = MAX_HOLD - 21  # checked monthly: sell at the last check before 6 months
STALE_DAYS = 5


def load_prices() -> tuple[pd.DataFrame, pd.DataFrame, pd.Series, dict[str, str]]:
    info = {r["symbol"]: r["industry"] for r in json.loads(SEED.read_text())}
    frames = {s: pd.read_csv(OHLC / f"{s}.csv", parse_dates=["day"], index_col="day")
              for s in info if (OHLC / f"{s}.csv").exists()}
    nifty = pd.read_csv(OHLC / "_NSEI.csv", parse_dates=["day"], index_col="day")["close"]
    close = pd.DataFrame({s: f.close for s, f in frames.items()}).reindex(nifty.index)
    value = pd.DataFrame({s: f.close * f.volume for s, f in frames.items()}).reindex(nifty.index)
    return close, value, nifty, info


def refresh() -> None:
    spec = importlib.util.spec_from_file_location("dl", ROOT / "strategies/pattern_study/download.py")
    dl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dl)
    syms = [r["symbol"] for r in json.loads(SEED.read_text())] + ["^NSEI"]
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(lambda s: dl.get(s, force=True), syms))


def decide(close: pd.DataFrame, value: pd.DataFrame, nifty: pd.Series, info: dict[str, str],
           day: pd.Timestamp, holdings: dict[str, pd.Timestamp], now: dt.date) -> dict:
    """The whole decision for one month-end close. Pure: same inputs, same answer."""
    close, value, nifty = close.loc[:day], value.loc[:day], nifty.loc[:day]
    day = close.index[-1]
    trend = nifty.rolling(TREND_DAYS).mean().iloc[-1]
    market_up = bool(nifty.iloc[-1] > trend)
    stale = (pd.Timestamp(now) - day).days > STALE_DAYS
    pool = value.iloc[-252:].median().dropna().nlargest(POOL).index
    score = (close.iloc[-1 - MOM_SKIP] / close.iloc[-1 - MOM_LOOK] - 1)[pool].dropna()
    ranked = list(score.sort_values(ascending=False).index)
    rank = {s: i + 1 for i, s in enumerate(ranked)}
    days_held = {s: int((close.index > b).sum()) for s, b in holdings.items()}
    sells, keeps = [], []
    for s in sorted(holdings):
        if not market_up:
            sells.append((s, f"Nifty {nifty.iloc[-1]:,.0f} is below its 200-day average {trend:,.0f}"))
        elif rank.get(s, 999) > KEEP_ZONE:
            sells.append((s, f"rank {rank.get(s, 'not in pool')}, outside the top {KEEP_ZONE}"))
        elif days_held[s] >= SELL_AFTER:
            sells.append((s, f"held {days_held[s]} trading days; would pass 6 months before the next check"))
        else:
            keeps.append((s, f"rank {rank[s]}"))
    buys = []
    if market_up and not stale:
        kept = {s for s, _ in keeps}
        per = {}
        for s in kept:
            per[info[s]] = per.get(info[s], 0) + 1
        for s in ranked:
            if len(kept) + len(buys) >= TOP:
                break
            if s in kept or per.get(info[s], 0) >= PER_INDUSTRY:
                continue
            if s in holdings and days_held[s] >= SELL_AFTER and rank[s] > TOP:
                continue
            buys.append((s, f"rank {rank[s]}, 6-1 month return {100 * score[s]:+.1f}%"))
            per[info[s]] = per.get(info[s], 0) + 1
    return {
        "day": day.date().isoformat(), "market_up": market_up, "stale": stale,
        "nifty": float(nifty.iloc[-1]), "nifty_200d": float(trend),
        "sells": sells, "keeps": keeps, "buys": buys,
        "prices": {s: float(close[s].iloc[-1]) for s in {*holdings, *(b for b, _ in buys)}},
        "industry": info,
    }


def read_holdings(path: Path | None) -> dict[str, pd.Timestamp]:
    if path is None or not path.exists():
        return {}
    with path.open() as f:
        return {r["symbol"]: pd.Timestamp(r["bought_on"]) for r in csv.DictReader(f)}


def show(d: dict, capital: float) -> None:
    per_stock = capital * STOCK_SHARE / TOP
    print(f"Momentum Rider, close of {d['day']}")
    print(f"Market: Nifty {d['nifty']:,.0f} vs 200-day {d['nifty_200d']:,.0f} -> "
          f"{'INVEST' if d['market_up'] else 'ALL IN LIQUID FUND'}")
    if d["stale"]:
        print("Data is stale: NO NEW BUYS (run without --offline to refresh).")
    for title, rows in (("SELL", d["sells"]), ("KEEP", d["keeps"]), ("BUY", d["buys"])):
        print(f"\n{title} ({len(rows)})")
        for s, why in rows:
            px = d["prices"].get(s)
            extra = f"  ~{int(per_stock // px)} shares at about Rs {px:,.2f}" if title == "BUY" and px else ""
            print(f"  {s:<12} {d['industry'][s]:<32} {why}{extra}")
    print(f"\nEach position: about Rs {per_stock:,.0f} (2.5% of Rs {capital:,.0f}); half the "
          "capital stays in a liquid fund. Suggestions only; no orders are sent.")


def log(d: dict) -> None:
    LOG.parent.mkdir(exist_ok=True)
    new = not LOG.exists()
    with LOG.open("a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["logged_at", "day", "market_up", "stale", "action", "symbol", "reason"])
        at = dt.datetime.now(dt.UTC).isoformat(timespec="seconds")
        rows = [(a, s, r) for a, key in (("SELL", "sells"), ("KEEP", "keeps"), ("BUY", "buys"))
                for s, r in d[key]] or [("NO_ACTION", "", "nothing to do")]
        for a, s, r in rows:
            w.writerow([at, d["day"], d["market_up"], d["stale"], a, s, r])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--capital", type=float, default=2_000_000)
    ap.add_argument("--holdings", type=Path, help="CSV with columns symbol,bought_on")
    ap.add_argument("--day", help="replay a past month-end (YYYY-MM-DD); implies no log")
    ap.add_argument("--offline", action="store_true", help="use cached prices")
    a = ap.parse_args()
    if not a.offline:
        refresh()
    close, value, nifty, info = load_prices()
    day = pd.Timestamp(a.day) if a.day else close.index[-1]
    now = day.date() if a.day else dt.date.today()
    d = decide(close, value, nifty, info, day, read_holdings(a.holdings), now)
    show(d, a.capital)
    if not a.day:
        log(d)


if __name__ == "__main__":
    sys.exit(main())
