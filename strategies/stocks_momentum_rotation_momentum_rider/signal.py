"""Momentum Rider (Nifty 500 momentum rotation): this month's sell, keep and buy list.

Run after 15:30 IST on the last trading day of the month, from the repo root:
    python3 strategies/stocks_momentum_rotation_momentum_rider/signal.py
    python3 strategies/stocks_momentum_rotation_momentum_rider/signal.py --capital 2000000 --holdings my.csv
    python3 strategies/stocks_momentum_rotation_momentum_rider/signal.py --offline

The Koshava app calls decide() (checked every few minutes; the list changes once a day).
On a new server the first check starts a background download of about 500 price files
(well under 2 minutes); until it finishes the app says the data is stale.
It only suggests. It sends no orders. Every live command-line run adds its actions to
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
  6. Trade once a month: the last trading day's close decides, orders go in the next
     morning as limit orders (delivery, no intraday). Trading daily or weekly was tested
     and did worse (more whipsaws and costs).
  7. NO NEW BUYS when the data is stale (last close more than 4 days old). Sells still allowed.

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
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rider  # noqa: E402

LOG = HERE / "logs" / "signal_log.csv"
STALE = "Price data is stale or missing"


def refresh() -> None:
    rider.refresh()


def decide(day: dt.date | None, *, now: dt.date, capital: float = rider.DEFAULT_CAPITAL) -> dict:
    """Koshava's shape: action, reasons, watch, plus the stock list. Never blocks on downloads."""
    rider.refresh_async()
    stocks, nifty, info = rider.load_all()
    if nifty is None or not stocks:
        return {"action": "NO ENTRY", "kind": "stocks",
                "reasons": [f"{STALE}: downloading the Nifty 500 prices now. Check again in a few minutes."]}
    p = rider.plan(stocks, nifty, info, today=day or now, capital=capital)
    reasons, watch = [], []
    trend = f"Nifty {p.nifty:,.0f} vs its 200-day average {p.nifty_200d:,.0f}"
    if p.stale:
        reasons.append(f"{STALE}: last close {p.day}. No new buys.")
    if not p.market_up:
        reasons.append(f"{trend}: below, so hold no stocks; all money in a liquid fund.")
    else:
        reasons.append(f"{trend}: above, so stay invested in the 20 strongest stocks.")
    if p.rebalance_day:
        reasons.append("Today is the monthly check: compare your holdings with this list; "
                       "buy the new names and sell the rest at tomorrow's open (limit orders).")
    else:
        watch.append(f"Next monthly check: {p.next_rebalance} after the close. "
                     "Until then, hold what you bought; this list is for reference.")
    act = p.rebalance_day and not p.stale
    return {
        "action": "ENTER" if act else "NO ENTRY",
        "kind": "stocks",
        "day": p.day.isoformat(),
        "close": p.nifty,
        "reasons": reasons,
        "watch": watch,
        "warnings": [] if p.market_up else ["Market below its 200-day average: sell all stocks at the monthly check."],
        "stocks": p.top if p.market_up else [],
        "next_rebalance": p.next_rebalance.isoformat(),
    }


def read_holdings(path: Path | None) -> dict[str, dt.date]:
    if path is None or not path.exists():
        return {}
    with path.open() as f:
        return {r["symbol"]: dt.date.fromisoformat(r["bought_on"]) for r in csv.DictReader(f)}


def show(p: rider.Plan, info: dict[str, str], capital: float) -> None:
    per_stock = capital * rider.STOCK_SHARE / rider.TOP
    print(f"Momentum Rider, close of {p.day}" + ("  (monthly check day)" if p.rebalance_day else
                                                 f"  (next monthly check {p.next_rebalance})"))
    print(f"Market: Nifty {p.nifty:,.0f} vs 200-day {p.nifty_200d:,.0f} -> "
          f"{'INVEST' if p.market_up else 'ALL IN LIQUID FUND'}")
    if p.stale:
        print("Data is stale: NO NEW BUYS (run without --offline to refresh).")
    price = {r["symbol"]: r for r in p.top}
    for title, rows in (("SELL", p.sells), ("KEEP", p.keeps), ("BUY", p.buys)):
        print(f"\n{title} ({len(rows)})")
        for s, why in rows:
            extra = (f"  ~{price[s]['shares']} shares at about Rs {price[s]['price']:,.2f}"
                     if title == "BUY" else "")
            print(f"  {s:<12} {info[s]:<32} {why}{extra}")
    print(f"\nEach position: about Rs {per_stock:,.0f} (2.5% of Rs {capital:,.0f}); half the "
          "capital stays in a liquid fund. Suggestions only; no orders are sent.")


def log(p: rider.Plan) -> None:
    LOG.parent.mkdir(exist_ok=True)
    new = not LOG.exists()
    with LOG.open("a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["logged_at", "day", "market_up", "stale", "action", "symbol", "reason"])
        at = dt.datetime.now(dt.UTC).isoformat(timespec="seconds")
        rows = [(a, s, r) for a, items in (("SELL", p.sells), ("KEEP", p.keeps), ("BUY", p.buys))
                for s, r in items] or [("NO_ACTION", "", "nothing to do")]
        for a, s, r in rows:
            w.writerow([at, p.day, p.market_up, p.stale, a, s, r])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--capital", type=float, default=rider.DEFAULT_CAPITAL)
    ap.add_argument("--holdings", type=Path, help="CSV with columns symbol,bought_on")
    ap.add_argument("--day", help="replay a past close within the cached 2 years (not logged)")
    ap.add_argument("--offline", action="store_true", help="use cached prices")
    a = ap.parse_args()
    if not a.offline:
        failed = rider.refresh()
        if failed:
            print(f"{failed} downloads failed; those stocks are left out.")
    stocks, nifty, info = rider.load_all()
    if nifty is None:
        sys.exit("No prices cached: run without --offline first.")
    today = dt.date.fromisoformat(a.day) if a.day else dt.date.today()
    p = rider.plan(stocks, nifty, info, today=today, holdings=read_holdings(a.holdings), capital=a.capital)
    show(p, info, a.capital)
    if not a.day:
        log(p)


if __name__ == "__main__":
    main()
