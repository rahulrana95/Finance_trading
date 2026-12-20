"""Swing Pilot (Nifty 50 EMA Two-Way Spread): is it time to enter?

Run after 15:30 IST on a trading day, from the repo root:
    python3 strategies/nifty50_ema_two_way_spread_swing_pilot/signal.py --units 7500 --credit 20
    python3 strategies/nifty50_ema_two_way_spread_swing_pilot/signal.py --day 2025-08-21 --offline
    python3 strategies/nifty50_ema_two_way_spread_swing_pilot/signal.py --year 2025 --offline
Check against real option prices: backtest.py in this folder.

It only suggests. It sends no orders. Every live run adds one line to logs/signal_log.csv
(append-only).

INPUTS
  Data (automatic): Nifty 50 daily closes, refreshed from Yahoo (Cross Pilot's data folder).
  --units   units you trade (default 7,500 = 115 lots of 65)
  --credit  premium you expect, in points (gives the exact max profit / max loss)
  --day / --offline / --year for replays.

THE RULES (EMA both ways, 1% away, 20-day trend; strategies/combo_search/both_ways.md)
  UP:   EMA 9 crosses above EMA 21 and Nifty's close is above its close 20 trading days
        earlier -> bull put spread: sell the put 1% below (rounded down to 50), buy the put
        200 points lower.
  DOWN: EMA 9 crosses below EMA 21 and Nifty's close is not above its close 20 days earlier
        -> bear call spread: sell the call 1% above (rounded up to 50), buy the call 200
        points higher.
  Both: nearest weekly expiry, hold to expiry, one position at a time, no entry on stale data.
  Check Budget, RBI policy and election-result weeks yourself.

Backtest (real NSE prices, 7,500 units on Rs 50 L): 2019 +10.9%, 2020 +2.7%, 2021 +2.8%,
2022 +10.0%, 2023 +3.6%, 2024 +13.1%, 2025 +24.2%, 2026 +26.7%; worst trade -Rs 11.5 L.
The call side alone made only about +2.4% a year with 3 losing years. Chosen with
hindsight; not a guarantee. Breaks AGENTS.md section 1 as written today (expiry under 6
days, short delta above 0.12): owner's rule change and 8 weeks of paper first.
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
NAME = "Swing Pilot (Nifty 50 EMA Two-Way Spread)"
LOG = HERE / "logs" / "signal_log.csv"
CALLS = True  # Up Pilot sets this to False


def _load(name: str, path: Path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


ema_sig = _load("ema_cross_signal", ROOT / "nifty50_9_21_ema_cross_spread_cross_pilot" / "signal.py")
IST = ema_sig.IST
PLAN_PCT = 1.0
WIDTH = 200
TREND_DAYS = 20
LOT = 65
DEFAULT_UNITS = 7_500
CAPITAL = 5_000_000


def open_until(log: Path) -> dt.date | None:
    """Expiry of the last ENTER in the live log (the position is open until then)."""
    if not log.exists():
        return None
    with open(log) as f:
        ends = [dt.date.fromisoformat(r["expiry"]) for r in csv.DictReader(f) if r["action"].startswith("ENTER")]
    return max(ends) if ends else None


def decide(day: dt.date | None, *, now: dt.date, busy_until: dt.date | None = None, bars=None,
           calls: bool | None = None, log: Path | None = None) -> dict:
    """The whole rule set for one day. Uses only data up to that day's close."""
    calls = CALLS if calls is None else calls
    bars = bars if bars is not None else ema_sig.load()
    if day is not None:
        bars = [b for b in bars if b.day <= day]
    c = [b.c for b in bars]
    i = len(bars) - 1
    b = bars[i]
    e9, e21 = ema_sig.ema(c, 9), ema_sig.ema(c, 21)
    up_cross = e9[i] > e21[i] and e9[i - 1] <= e21[i - 1]
    down_cross = e9[i] < e21[i] and e9[i - 1] >= e21[i - 1]
    trend_up = c[i] > c[i - TREND_DAYS]
    out = {"day": b.day, "close": b.c, "close_20": c[i - TREND_DAYS], "ema9": e9[i], "ema21": e21[i],
           "up_cross": up_cross, "down_cross": down_cross, "trend_up": trend_up, "side": None,
           "reasons": [], "watch": []}
    if day is None:
        gap = (now - b.day).days
        if gap > 1 and not (now.weekday() >= 5 and b.day.weekday() == 4 and gap <= 3):
            out["reasons"].append(f"data is stale: last bar {b.day}, today {now}")
    if up_cross:
        out["side"] = "PUT"
        if not trend_up:
            out["reasons"].append(f"up cross, but Nifty {b.c:,.0f} is not above its close {TREND_DAYS} days ago ({c[i - TREND_DAYS]:,.0f})")
    elif down_cross and calls:
        out["side"] = "CALL"
        if trend_up:
            out["reasons"].append(f"down cross, but Nifty {b.c:,.0f} is still above its close {TREND_DAYS} days ago ({c[i - TREND_DAYS]:,.0f})")
    elif down_cross:
        out["reasons"].append("down cross today: this algo trades up crosses only")
    else:
        out["reasons"].append("no EMA 9/21 cross today")
    if busy_until is None and day is None:
        busy_until = open_until(log or LOG)
    if busy_until is not None and b.day < busy_until:
        out["reasons"].append(f"a position is still open until the {busy_until:%d %b} expiry (one at a time)")
    out["action"] = "NO ENTRY" if out["reasons"] else ("ENTER: bull put spread" if out["side"] == "PUT" else "ENTER: bear call spread")
    out["expiry"] = ema_sig.next_expiry(b.day)
    out["days_to_expiry"] = (out["expiry"] - b.day).days
    if out["side"] == "CALL":
        out["short"] = ema_sig.round_up(b.c * (1 + PLAN_PCT / 100))
        out["hedge"] = out["short"] + WIDTH
    else:
        out["short"] = ema_sig.round_down(b.c * (1 - PLAN_PCT / 100))
        out["hedge"] = out["short"] - WIDTH
    level = ema_sig.cross_price(e9[i], e21[i])
    if e9[i] <= e21[i]:
        out["watch"].append(f"EMA: a close above about {level:,.0f} makes an UP cross (put side)")
    elif calls:
        out["watch"].append(f"EMA: a close below about {level:,.0f} makes a DOWN cross (call side)")
    else:
        out["watch"].append(f"EMA: a close below about {level:,.0f} makes a down cross (no trade; it resets for the next up cross)")
    return out


def payoff(units: int, credit: float) -> dict:
    lots = units // LOT
    units = lots * LOT
    return {"lots": lots, "units": units, "max_loss": (WIDTH - credit) * units, "max_profit": credit * units}


def show(d: dict, units: int, credit: float, name: str = NAME) -> None:
    print(f"\n{name}, {d['day']:%a %d %b %Y}\n")
    print(f"  Close {d['close']:,.2f}   20 days ago {d['close_20']:,.2f} (trend {'UP' if d['trend_up'] else 'NOT UP'})")
    tag = "  -> UP CROSS today" if d["up_cross"] else "  -> DOWN CROSS today" if d["down_cross"] else ""
    print(f"  EMA 9 {d['ema9']:,.2f} / EMA 21 {d['ema21']:,.2f}{tag}")
    print(f"\n  >>> {d['action']} <<<")
    for r in d["reasons"]:
        print(f"      - {r}")
    if d["action"].startswith("ENTER"):
        p = payoff(units, credit)
        kind = "PE" if d["side"] == "PUT" else "CE"
        print("\n  ORDER (buy the hedge first, then sell the short; limit orders):")
        print(f"    1. BUY  NIFTY {d['expiry']:%d %b %Y} {d['hedge']} {kind}   x {p['lots']} lots ({p['units']:,} units)")
        print(f"    2. SELL NIFTY {d['expiry']:%d %b %Y} {d['short']} {kind}   x {p['lots']} lots ({p['units']:,} units)")
        print(f"  Expiry {d['expiry']:%a %d %b} ({d['days_to_expiry']} calendar days). Hold to expiry; the hedge caps the loss.")
        if credit:
            print(f"\n  If you collect {credit:g} points: most it can make +Rs {p['max_profit']:,.0f}; "
                  f"most it can lose -Rs {p['max_loss']:,.0f} ({p['max_loss'] / CAPITAL:.0%} of Rs 50 L).")
        else:
            print(f"\n  Most it can lose (before the premium): -Rs {WIDTH * p['units']:,.0f}. Add --credit POINTS for the exact payoff.")
        print("\n  Warnings:")
        print("    - Enter at 15:20-15:25 today or skip; one day late tested much worse.")
        print("    - Check the calendar: skip Budget, RBI policy, election-result and big-event weeks.")
        print(f"    - If {d['expiry']:%a %d %b} is a market holiday, expiry moves to the trading day before.")
        print("    - Breaks AGENTS.md section 1 today: owner's rule change and 8 weeks of paper first.")
    else:
        print()
        for w in d["watch"]:
            print(f"  Watch: {w}")
    print()


def log(d: dict, units: int, credit: float, path: Path = LOG) -> None:
    new = not path.exists()
    path.parent.mkdir(exist_ok=True)
    enter = d["action"].startswith("ENTER")
    with open(path, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["run_at", "bar_day", "close", "close_20", "up_cross", "down_cross", "trend_up",
                        "action", "reasons", "short", "hedge", "expiry", "units", "credit"])
        w.writerow([dt.datetime.now(IST).isoformat(timespec="seconds"), d["day"], d["close"], d["close_20"],
                    d["up_cross"], d["down_cross"], d["trend_up"], d["action"], "; ".join(d["reasons"]),
                    d["short"] if enter else "", d["hedge"] if enter else "", d["expiry"],
                    payoff(units, credit)["units"] if enter else 0, credit])


def year(y: int, calls: bool, name: str) -> None:
    bars = ema_sig.load()
    print(f"\n{name}, every EMA 9/21 cross in {y} (price only, one position at a time)\n")
    print(f"  {'Day':<12}{'Cross':<7}{'Close':>9}  {'Decision':<25}{'Sell/Buy':<14}{'Expiry':<8}Why not")
    busy = None
    for b in [x for x in bars if x.day.year == y]:
        d = decide(b.day, now=b.day, busy_until=busy, bars=bars, calls=calls)
        if not (d["up_cross"] or d["down_cross"]):
            continue
        enter = d["action"].startswith("ENTER")
        if enter:
            busy = d["expiry"]
        legs = f"{d['short']}/{d['hedge']}" if enter else ""
        print(f"  {b.day!s:<12}{'UP' if d['up_cross'] else 'DOWN':<7}{d['close']:>9,.0f}  {d['action']:<25}{legs:<14}"
              f"{d['expiry']:%d %b}  {'; '.join(d['reasons'])}")
    print()


def main(calls: bool = CALLS, name: str = NAME, log_path: Path = LOG) -> None:
    p = argparse.ArgumentParser(description=name)
    p.add_argument("--day", type=dt.date.fromisoformat, help="decide as of this past day")
    p.add_argument("--offline", action="store_true", help="do not download, use the cached CSVs")
    p.add_argument("--year", type=int, help="list every EMA cross in this year and the decision")
    p.add_argument("--units", type=int, default=DEFAULT_UNITS, help="units to trade (default 7500)")
    p.add_argument("--credit", type=float, default=0.0, metavar="POINTS", help="premium you expect, in points")
    a = p.parse_args()
    if not a.offline:
        try:
            ema_sig.refresh()
        except Exception as exc:  # noqa: BLE001 (any download failure means: use the cache, and say so)
            print(f"Could not refresh data ({exc}); using the cached files.", file=sys.stderr)
    if a.year:
        year(a.year, calls, name)
        return
    d = decide(a.day, now=dt.datetime.now(IST).date(), calls=calls, log=log_path)
    show(d, a.units, a.credit, name)
    if a.day is None:
        log(d, a.units, a.credit, log_path)


if __name__ == "__main__":
    main()
