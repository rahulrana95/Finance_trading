"""Momentum Rider backtest: every entry and exit signal, 2015 to today, from the live rules.

Runs rider.plan() (the same code the signal and the Koshava app use) on the close of the
last trading day of every month, then fills the orders at the next day's open:
  - SELL signals: out of the top 40, held close to 6 months, or Nifty below its 200-day average.
  - BUY signals: the strongest stocks that are not held, up to 20, at most 2 per industry.
Each stock gets 2.5% of the account's value at that check (half the account in stocks);
money not in stocks earns 6% a year (liquid fund). Costs: delivery charges and slippage,
0.225% each side.

Prices: data/stocks/ohlc (2013 onward; fetch with strategies/pattern_study/download.py).
Writes trades.csv, results.json (read by the Koshava app) and prints a summary.

Caveat: the stock list is today's Nifty 500, so stocks that fell out are missing
(survivorship bias); expect less than this. Not a guarantee.
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rider  # noqa: E402

ROOT = HERE.parents[1]
OHLC = ROOT / "data" / "stocks" / "ohlc"
START = dt.date(2015, 1, 1)
CAPITAL = rider.DEFAULT_CAPITAL
COST_SIDE = 0.00225
CASH_DAILY = 1.06 ** (1 / 252) - 1


def opens(symbol: str) -> dict[dt.date, float]:
    p = OHLC / f"{symbol.replace('^', '_')}.csv"
    with p.open() as f:
        return {dt.date.fromisoformat(r["day"]): float(r["open"]) for r in csv.DictReader(f)}


def main() -> None:
    rider.DATA = OHLC  # same file layout: day, ..., close, volume
    stocks, nifty, info = rider.load_all()
    assert nifty is not None, "run strategies/pattern_study/download.py first"
    open_px = {s: opens(s) for s in stocks}
    close_px = {s: dict(zip(x.days, x.closes, strict=True)) for s, x in stocks.items()}
    days = [d for d in nifty.days if d >= START]
    held: dict[str, dict] = {}  # symbol -> entry info
    cash = float(CAPITAL)
    trades: list[dict] = []
    curve: list[tuple[dt.date, float]] = []
    last_px: dict[str, float] = {}

    def value(day: dt.date) -> float:
        for s in held:
            last_px[s] = close_px[s].get(day, last_px.get(s, held[s]["entryPrice"]))
        return cash + sum(h["shares"] * last_px[s] for s, h in held.items())

    pending: rider.Plan | None = None
    for i, day in enumerate(days):
        if pending is not None:  # fill yesterday's signals at today's open
            for sym, why in pending.sells:
                h = held.pop(sym)
                px = open_px[sym].get(day) or close_px[sym].get(day) or last_px[sym]
                cash += h["shares"] * px * (1 - COST_SIDE)
                cost_in = h["shares"] * h["entryPrice"] * (1 + COST_SIDE)
                rupees = h["shares"] * px * (1 - COST_SIDE) - cost_in
                trades.append({
                    **{k: v for k, v in h.items() if k != "bought_on"},
                    "exit": day.isoformat(), "exitPrice": round(px, 2), "reason": why,
                    "rupees": round(rupees), "returnPct": round(100 * rupees / cost_in, 2),
                    "days": (day - dt.date.fromisoformat(h["entry"])).days,
                })
            budget = pending_value * rider.STOCK_SHARE / rider.TOP
            for sym, why in pending.buys:
                px = open_px[sym].get(day)
                if not px:
                    continue
                shares = int(budget // px)
                if shares < 1 or shares * px * (1 + COST_SIDE) > cash:
                    continue
                cash -= shares * px * (1 + COST_SIDE)
                held[sym] = {"symbol": sym, "industry": info[sym], "entry": day.isoformat(),
                             "entryPrice": round(px, 2), "shares": shares, "signal": why,
                             "bought_on": pending.day}
                last_px[sym] = px
            pending = None
        cash *= 1 + CASH_DAILY
        v = value(day)
        curve.append((day, v))
        if rider.is_month_end(day) and i + 1 < len(days):
            pending = rider.plan(stocks, nifty, info, today=day,
                                 holdings={s: h["bought_on"] for s, h in held.items()}, capital=v)
            pending_value = v
    # still open at the end: marked at the last close
    end = days[-1]
    open_rows = [{**{k: v for k, v in h.items() if k != "bought_on"}, "exit": None,
                  "exitPrice": round(last_px[s], 2), "reason": "still held",
                  "rupees": round(h["shares"] * (last_px[s] - h["entryPrice"])),
                  "returnPct": round(100 * (last_px[s] / h["entryPrice"] - 1), 2),
                  "days": (end - dt.date.fromisoformat(h["entry"])).days} for s, h in held.items()]
    write(trades, open_rows, curve)


def write(trades: list[dict], open_rows: list[dict], curve: list[tuple[dt.date, float]]) -> None:
    cols = ["symbol", "industry", "entry", "entryPrice", "signal", "exit", "exitPrice", "reason",
            "shares", "rupees", "returnPct", "days"]
    with (HERE / "trades.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for t in [*trades, *open_rows]:
            w.writerow({c: t[c] for c in cols})
    years = sorted({d.year for d, _ in curve})
    by_year = []
    for y in years:
        pts = [v for d, v in curve if d.year == y]
        prev = [v for d, v in curve if d.year == y - 1]
        start = prev[-1] if prev else CAPITAL
        mine = [t for t in trades if t["exit"][:4] == str(y)]
        by_year.append({"year": y, "trades": len(mine), "won": sum(t["rupees"] > 0 for t in mine),
                        "roiPct": round(100 * (pts[-1] / start - 1), 2),
                        "worstTrade": min((t["rupees"] for t in mine), default=0)})
    first, last = curve[0], curve[-1]
    yrs = (last[0] - first[0]).days / 365.25
    cagr = 100 * ((last[1] / CAPITAL) ** (1 / yrs) - 1)
    peak, dd = 0.0, 0.0
    for _, v in curve:
        peak = max(peak, v)
        dd = min(dd, v / peak - 1)
    worst = min(trades, key=lambda t: t["rupees"])
    exits: dict[str, int] = {}
    for t in trades:
        key = ("market below 200-day" if "below its 200-day" in t["reason"] else
               "out of top 40" if "outside the top" in t["reason"] else "6-month limit")
        exits[key] = exits.get(key, 0) + 1
    summary = {
        "years": by_year, "avgRoiPct": round(cagr, 2), "cagrPct": round(cagr, 2),
        "maxDrawdownPct": round(100 * dd, 2),
        "losingYears": sum(y["roiPct"] < 0 for y in by_year),
        "trades": len(trades), "won": sum(t["rupees"] > 0 for t in trades),
        "avgReturnPct": round(statistics.fmean(t["returnPct"] for t in trades), 2),
        "avgDays": round(statistics.fmean(t["days"] for t in trades)),
        "worstTrade": {"day": worst["exit"], "rupees": worst["rupees"], "symbol": worst["symbol"]},
        "totalRupees": round(last[1] - CAPITAL), "exitReasons": exits, "openNow": len(open_rows),
    }
    out = {
        "generated": dt.date.today().isoformat(), "kind": "stocks", "capital": CAPITAL,
        "units": 0, "source": "strategies/stocks_momentum_rotation_momentum_rider/backtest.py",
        "notes": [
            "Runs the live rules (rider.plan) at every month-end close; orders fill at the next open.",
            "Today's Nifty 500 list: stocks that fell out are missing, so expect less. Not a guarantee.",
        ],
        "summary": summary,
        "trades": [*trades, *open_rows][::-1],
    }
    (HERE / "results.json").write_text(json.dumps(out, separators=(",", ":")) + "\n")
    print(json.dumps({k: v for k, v in summary.items() if k != "years"}, indent=1))
    for y in by_year:
        print(y)


if __name__ == "__main__":
    main()
