"""Trend Rider (Nifty 50 Trend Put Spread): is it time to enter? (both signals, put side, 20-day trend)

Run after 15:30 IST on a trading day, from the repo root:
    python3 strategies/nifty50_trend_put_spread_trend_rider/signal.py                          decide for today
    python3 strategies/nifty50_trend_put_spread_trend_rider/signal.py --units 7500 --credit 18 size and payoff for your order
    python3 strategies/nifty50_trend_put_spread_trend_rider/signal.py --day 2025-08-21 --offline   replay a past day
    python3 strategies/nifty50_trend_put_spread_trend_rider/signal.py --year 2025 --offline        every signal in a year
To check the algo against real option prices (2019-2026), see backtest.py in this folder.

It only suggests. It sends no orders. Every live run adds one line to logs/signal_log_v2.csv
(append-only).

INPUTS
  Data (automatic): Nifty 50 daily open/high/low/close, refreshed from Yahoo into
  nifty50_9_21_ema_cross_spread_cross_pilot/data/nifty50_daily.csv.
  --units   units you will trade (default 7,500 = about 115 lots of 65)
  --credit  premium you expect to collect, in points (optional: gives the exact payoff)
  --day / --offline / --year for replays.

THE RULES (the best combination in strategies/combo_search, real NSE prices 2019-2026)
  1. Signal at the day's close, either of:
       - EMA 9 crosses above EMA 21, or
       - the MACD (12, 26, 9) histogram closes green after red.
  2. Trend check: Nifty's close is above its close 20 trading days earlier.
  3. Trade: bull put spread in the nearest weekly expiry. Sell the put 1% below the close
     (rounded down to 50), buy the put 200 points lower. Hold to expiry.
  4. One position at a time: no new entry while the last one has not expired.
  5. Skip the trade if the credit (sold put minus bought put) is under 10 points. Such trades
     (mostly entries the day before expiry) made about Rs 22 K each for about Rs 13 L at risk.
  6. NO ENTRY when the data is stale or missing.
  7. Check Budget, RBI policy and election-result weeks yourself.

Backtest at 7,500 units on Rs 50 L (backtest.py, real option prices, all charges), with
rule 5: 2019 +18.5%, 2020 +41.3%, 2021 +27.3%, 2022 +6.4%, 2023 +3.4%, 2024 +32.4%, 2025
+28.0%, 2026 +16.7% (54 trades, 52 won; without rule 5: 71 trades, +22.7% a year). Chosen from 5,184 combinations after seeing these years, so expect less in future
(the honest walk-forward gave about +7.6% a year). A full loss is about -Rs 14 L at 7,500
units. Not a guarantee. Breaks AGENTS.md section 1 as written today (expiry under 6 days,
short delta above 0.12): needs the owner's rule change and 8 weeks of paper first.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
LOG = HERE / "logs" / "signal_log_v2.csv"  # 20-day trend version; signal_log.csv holds the old 50-day runs


def _load(name: str, path: Path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


ema_sig = _load("ema_cross_signal", ROOT / "nifty50_9_21_ema_cross_spread_cross_pilot" / "signal.py")
macd_sig = _load("macd_flip_signal", ROOT / "nifty50_macd_flip_spread_green_flip" / "signal.py")
IST = ema_sig.IST
PLAN_PCT = 1.0
WIDTH = 200
TREND_DAYS = 20
MIN_CREDIT = 10.0  # points; below this the trade is skipped (rule 5)
LOT = 65
DEFAULT_UNITS = 7_500
CAPITAL = 5_000_000


def open_until() -> dt.date | None:
    """Expiry of the last ENTER in the live log (the position is open until then)."""
    if not LOG.exists():
        return None
    with open(LOG) as f:
        ends = [dt.date.fromisoformat(r["expiry"]) for r in csv.DictReader(f) if r["action"].startswith("ENTER")]
    return max(ends) if ends else None


def decide(day: dt.date | None, *, now: dt.date, busy_until: dt.date | None = None, bars=None) -> dict:
    """The whole rule set for one day. Uses only data up to that day's close."""
    bars = bars if bars is not None else ema_sig.load()
    if day is not None:
        bars = [b for b in bars if b.day <= day]
    c = [b.c for b in bars]
    i = len(bars) - 1
    b = bars[i]
    e9, e21 = ema_sig.ema(c, 9), ema_sig.ema(c, 21)
    _, _, _, hist = macd_sig.macd(c)
    ema_up = e9[i] > e21[i] and e9[i - 1] <= e21[i - 1]
    macd_green = hist[i - 1] < 0 < hist[i]
    trend_up = c[i] > c[i - TREND_DAYS]
    out = {
        "day": b.day, "close": b.c, "close_20": c[i - TREND_DAYS], "ema9": e9[i], "ema21": e21[i], "hist": hist[i],
        "ema_up": ema_up, "macd_green": macd_green, "trend_up": trend_up, "reasons": [], "watch": [],
    }
    if day is None:
        gap = (now - b.day).days
        weekend_ok = now.weekday() >= 5 and b.day.weekday() == 4 and gap <= 3
        if gap > 1 and not weekend_ok:
            out["reasons"].append(f"data is stale: last bar {b.day}, today {now}")
    if not (ema_up or macd_green):
        out["reasons"].append("no up signal today (no EMA 9/21 up cross, no MACD green flip)")
    if not trend_up:
        out["reasons"].append(f"Nifty {b.c:,.0f} is not above its close {TREND_DAYS} days ago ({c[i - TREND_DAYS]:,.0f})")
    if busy_until is None and day is None:
        busy_until = open_until()
    if busy_until is not None and b.day < busy_until:
        out["reasons"].append(f"a position is still open until the {busy_until:%d %b} expiry (one at a time)")
    out["action"] = "NO ENTRY" if out["reasons"] else "ENTER: bull put spread"
    out["expiry"] = ema_sig.next_expiry(b.day)
    out["days_to_expiry"] = (out["expiry"] - b.day).days
    out["short"] = ema_sig.round_down(b.c * (1 - PLAN_PCT / 100))
    out["hedge"] = out["short"] - WIDTH
    if e9[i] <= e21[i]:
        out["watch"].append(f"EMA: a close above about {ema_sig.cross_price(e9[i], e21[i]):,.0f} makes an UP cross")
    if hist[i] < 0:
        e12, e26, sig, _ = macd_sig.macd(c)
        out["watch"].append(f"MACD: a close above about {macd_sig.flip_price(e12[i], e26[i], sig[i]):,.0f} turns the bar green")
    if not trend_up:
        out["watch"].append(f"Trend: needs a close above {c[i - TREND_DAYS + 1]:,.0f} (the close 20 days before tomorrow)")
    return out


def apply_credit(d: dict, credit: float) -> dict:
    """Rule 5: an ENTER becomes NO ENTRY when the credit you can get is under MIN_CREDIT points."""
    if d["action"].startswith("ENTER") and 0 < credit < MIN_CREDIT:
        d["reasons"].append(f"credit {credit:g} points is under {MIN_CREDIT:g}: too little premium for the risk, skip")
        d["action"] = "NO ENTRY"
    return d


def payoff(units: int, credit: float) -> dict:
    lots = units // LOT
    units = lots * LOT
    return {"lots": lots, "units": units, "max_loss": (WIDTH - credit) * units, "max_profit": credit * units}


def show(d: dict, units: int, credit: float) -> None:
    print(f"\nTrend Rider (Nifty 50 Trend Put Spread), {d['day']:%a %d %b %Y}\n")
    print(f"  Close {d['close']:,.2f}   20 days ago {d['close_20']:,.2f} (trend {'UP' if d['trend_up'] else 'NOT UP'})")
    print(f"  EMA 9 {d['ema9']:,.2f} / EMA 21 {d['ema21']:,.2f}{'  -> UP CROSS today' if d['ema_up'] else ''}")
    print(f"  MACD histogram {d['hist']:+.1f}{'  -> GREEN FLIP today' if d['macd_green'] else ''}")
    print(f"\n  >>> {d['action']} <<<")
    for r in d["reasons"]:
        print(f"      - {r}")
    if d["action"].startswith("ENTER"):
        p = payoff(units, credit)
        print(f"\n  ORDER (buy the hedge first, then sell the short; limit orders):")
        print(f"    1. BUY  NIFTY {d['expiry']:%d %b %Y} {d['hedge']} PE   x {p['lots']} lots ({p['units']:,} units)")
        print(f"    2. SELL NIFTY {d['expiry']:%d %b %Y} {d['short']} PE   x {p['lots']} lots ({p['units']:,} units)")
        print(f"  Expiry {d['expiry']:%a %d %b} ({d['days_to_expiry']} calendar days). Hold to expiry; the hedge caps the loss.")
        if credit:
            print(f"\n  If you collect {credit:g} points: most it can make +Rs {p['max_profit']:,.0f}; "
                  f"most it can lose -Rs {p['max_loss']:,.0f} ({p['max_loss'] / CAPITAL:.0%} of Rs 50 L).")
        else:
            print(f"\n  Most it can lose (before the premium): -Rs {WIDTH * p['units']:,.0f}. "
                  "Add --credit POINTS for the exact payoff.")
            print(f"  Enter only if the credit (SELL put price - BUY put price) is at least {MIN_CREDIT:g} points.")
        print("\n  Warnings:")
        print("    - Check the calendar: skip Budget, RBI policy, election-result and big-event weeks.")
        print(f"    - If {d['expiry']:%a %d %b} is a market holiday, expiry moves to the trading day before.")
        print("    - Breaks AGENTS.md section 1 today: owner's rule change and 8 weeks of paper first.")
    elif d["watch"]:
        print()
        for w in d["watch"]:
            print(f"  Watch: {w}")
    print()


def log(d: dict, units: int, credit: float) -> None:
    new = not LOG.exists()
    LOG.parent.mkdir(exist_ok=True)
    enter = d["action"].startswith("ENTER")
    with open(LOG, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["run_at", "bar_day", "close", "close_20", "ema_up_cross", "macd_green_flip", "trend_up",
                        "action", "reasons", "short", "hedge", "expiry", "units", "credit"])
        w.writerow([dt.datetime.now(IST).isoformat(timespec="seconds"), d["day"], d["close"], d["close_20"],
                    d["ema_up"], d["macd_green"], d["trend_up"], d["action"], "; ".join(d["reasons"]),
                    d["short"] if enter else "", d["hedge"] if enter else "", d["expiry"],
                    payoff(units, credit)["units"] if enter else 0, credit])


def year(y: int) -> None:
    bars = ema_sig.load()
    print(f"\nTrend Rider (Nifty 50 Trend Put Spread), every up signal in {y} (price only, one position at a time)\n")
    print(f"  {'Day':<12}{'Signal':<10}{'Close':>9}  {'Decision':<24}{'Sell/Buy':<14}{'Expiry':<8}Why not")
    busy = None
    for b in [x for x in bars if x.day.year == y]:
        d = decide(b.day, now=b.day, busy_until=busy, bars=bars)
        if not (d["ema_up"] or d["macd_green"]):
            continue
        if d["action"].startswith("ENTER"):
            busy = d["expiry"]
        sig = "+".join(x for x, on in (("EMA", d["ema_up"]), ("MACD", d["macd_green"])) if on)
        why = "; ".join(r for r in d["reasons"] if not r.startswith("no up signal"))
        legs = f"{d['short']}/{d['hedge']}" if d["action"].startswith("ENTER") else ""
        print(f"  {b.day!s:<12}{sig:<10}{d['close']:>9,.0f}  {d['action']:<24}{legs:<14}"
              f"{d['expiry']:%d %b}  {why}")
    print()


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--day", type=dt.date.fromisoformat, help="decide as of this past day")
    p.add_argument("--offline", action="store_true", help="do not download, use the cached CSVs")
    p.add_argument("--year", type=int, help="list every up signal in this year and the decision")
    p.add_argument("--units", type=int, default=DEFAULT_UNITS, help="units to trade (default 7500)")
    p.add_argument("--credit", type=float, default=0.0, metavar="POINTS", help="premium you expect, in points")
    a = p.parse_args()
    if not a.offline:
        try:
            ema_sig.refresh()
        except Exception as exc:  # noqa: BLE001 (any download failure means: use the cache, and say so)
            print(f"Could not refresh data ({exc}); using the cached files.", file=sys.stderr)
    if a.year:
        year(a.year)
        return
    d = apply_credit(decide(a.day, now=dt.datetime.now(IST).date()), a.credit)
    show(d, a.units, a.credit)
    if a.day is None:
        log(d, a.units, a.credit)


if __name__ == "__main__":
    main()
