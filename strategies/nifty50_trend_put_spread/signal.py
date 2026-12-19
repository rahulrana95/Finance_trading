"""Nifty 50 Trend Put Spread: is it time to enter? (both signals, put side only)

Run after 15:30 IST on a trading day, from the repo root:
    python3 strategies/nifty50_trend_put_spread/signal.py                       refresh data, decide for today
    python3 strategies/nifty50_trend_put_spread/signal.py --risk 100000 --credit 20
    python3 strategies/nifty50_trend_put_spread/signal.py --day 2026-11-02 --offline   replay a past day
    python3 strategies/nifty50_trend_put_spread/signal.py --year 2026 --offline        every signal in a year

It only suggests. It sends no orders. Every live run adds one line to logs/signal_log.csv
(append-only).

THE RULES (strategies/portfolio_2026: README.md and loser_check.py):
  1. Signal, at the day's close, either of:
       - EMA 9 crosses above EMA 21 (Nifty 50 9-21 EMA Cross Spread), or
       - the MACD (12, 26, 9) histogram closes green after red (Nifty 50 MACD Flip Spread).
     Both on the same day still means ONE trade, and at most one trade per expiry.
  2. Only when Nifty closes above its 50-day average. Only the put side: no call spreads.
  3. Trade: bull put spread in the nearest weekly expiry. Sell the put 1% below the close
     (rounded down to 50), buy the put 200 points lower. Hold to expiry.
  4. Size: lots = --risk / ((200 - credit) x 65). --risk is the most you accept to lose on
     this one trade (default Rs 50,000, the GOAL.md weekly limit).
  5. NO ENTRY when the data is stale or missing, or India VIX jumped more than 10% in 5 days.
  6. Check Budget, RBI policy and election-result weeks yourself.

Past record (2016-2026, index prices with 2026's average premiums, so rough): about 9.5
trades a year, 97 of 104 won, about Rs 8,500 per lot per year, worst year -Rs 1,036 per lot,
worst trade about -Rs 11,700 per lot (21 Aug 2025). Not a guarantee.
Breaks AGENTS.md section 1 as written today (expiry under 6 days, short delta about 0.2 to
0.3): needs the owner's rule change and 8 weeks of paper trading before real money.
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
LOG = HERE / "logs" / "signal_log.csv"


def _load(name: str, path: Path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


ema_sig = _load("ema_cross_signal", ROOT / "nifty50_9_21_ema_cross_spread" / "signal.py")
macd_sig = _load("macd_flip_signal", ROOT / "nifty50_macd_flip_spread" / "signal.py")
IST = ema_sig.IST
PLAN_PCT = 1.0


def entered_expiries() -> set[str]:
    """Expiries this setup already said ENTER for, from the live log."""
    if not LOG.exists():
        return set()
    with open(LOG) as f:
        return {r["expiry"] for r in csv.DictReader(f) if r["action"].startswith("ENTER")}


def decide(day: dt.date | None, *, now: dt.date, taken: set[str] | None = None) -> dict:
    e = ema_sig.decide(day, now=now)
    m = macd_sig.decide(day, now=now)
    ema_up = e["crossed"] and e["trend"] == "up"
    macd_green = m["flipped"] and m["colour"] == "green"
    out = {
        "day": e["day"], "close": e["close"], "sma50": e["sma50"], "vix": e["vix"], "vix_change": e["vix_change"],
        "ema_up": ema_up, "macd_green": macd_green, "expiry": e["expiry"], "days_to_expiry": e["days_to_expiry"],
        "hist": m["hist"], "trend": e["trend"], "reasons": [], "legs": [],
        "watch": [],
    }
    stale = [r for r in e["reasons"] if r.startswith("data is stale") or r.startswith("no India VIX")]
    out["reasons"] += stale
    if not (ema_up or macd_green):
        out["reasons"].append("no up signal today (no EMA 9/21 up cross, no MACD green flip)")
    if out["sma50"] is not None and out["close"] < out["sma50"]:
        out["reasons"].append(f"Nifty {out['close']:,.0f} is below its 50-day average {out['sma50']:,.0f}")
    if e["vix_change"] is not None and e["vix_change"] > ema_sig.VIX_JUMP_PCT:
        out["reasons"].append(f"India VIX up {e['vix_change']:.1f}% in 5 days (limit {ema_sig.VIX_JUMP_PCT:g}%)")
    if taken is None:
        taken = entered_expiries() if day is None else set()
    if str(out["expiry"]) in taken:
        out["reasons"].append(f"already entered for the {out['expiry']:%d %b} expiry (one trade per expiry)")
    out["action"] = "NO ENTRY" if out["reasons"] else "ENTER: bull put spread"
    short = ema_sig.round_down(out["close"] * (1 - PLAN_PCT / 100))
    out["short"], out["hedge"] = short, short - ema_sig.HEDGE_POINTS
    out["legs"] = [f"SELL {short} PE, BUY {short - ema_sig.HEDGE_POINTS} PE (short {PLAN_PCT:g}% below)"]
    if e["trend"] == "down":
        out["watch"].append(f"EMA: a close above about {e['cross_at']:,.0f} makes an UP cross")
    if m["colour"] == "red":
        out["watch"].append(f"MACD: a close above about {m['next_flip_at']:,.0f} turns the bar green")
    return out


def show(d: dict, risk: float, credit: float) -> None:
    print(f"\nNifty 50 Trend Put Spread, {d['day']:%a %d %b %Y}\n")
    avg = "n/a" if d["sma50"] is None else f"{d['sma50']:,.2f} ({'above' if d['close'] >= d['sma50'] else 'BELOW'})"
    vc = "n/a" if d["vix_change"] is None else f"{d['vix_change']:+.1f}% over 5 days"
    print(f"  Close {d['close']:,.2f}   50-day average {avg}")
    print(f"  EMA 9/21 trend {d['trend'].upper()}{', UP CROSS today' if d['ema_up'] else ''}   "
          f"MACD histogram {d['hist']:+.1f}{', GREEN FLIP today' if d['macd_green'] else ''}")
    print(f"  India VIX {d['vix'] if d['vix'] is not None else 'n/a'} ({vc})")
    print(f"\n  >>> {d['action']} <<<")
    for r in d["reasons"]:
        print(f"      - {r}")
    if d["action"].startswith("ENTER"):
        print(f"\n  Expiry: {d['expiry']:%a %d %b %Y} ({d['days_to_expiry']} calendar days). Hold to expiry; the hedge caps the loss.")
        for leg in d["legs"]:
            print(f"    {leg}")
        print()
        for line in ema_sig.sizing_lines(ema_sig.size_lots(risk, credit), credit):
            print(f"  {line}")
        print("\n  Past record (2016-2026, rough): 97 of 104 won, about Rs 8,500 per lot a year, worst trade about -Rs 11,700 per lot.")
        print("\n  Warnings:")
        print("    - Check the calendar: skip Budget, RBI policy, election-result and big-event weeks.")
        print(f"    - If {d['expiry']:%a %d %b} is a market holiday, expiry moves to the trading day before.")
        print("    - Breaks AGENTS.md section 1 today (expiry under 6 days, short delta above 0.12): "
              "owner's rule change and 8 weeks of paper first.")
    elif d["watch"]:
        print()
        for w in d["watch"]:
            print(f"  Watch: {w}")
    print()


def log(d: dict, risk: float, credit: float) -> None:
    new = not LOG.exists()
    LOG.parent.mkdir(exist_ok=True)
    z = ema_sig.size_lots(risk, credit)
    with open(LOG, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["run_at", "bar_day", "close", "sma50", "ema_up_cross", "macd_green_flip", "vix", "action",
                        "reasons", "short", "hedge", "expiry", "risk", "credit", "lots"])
        enter = d["action"].startswith("ENTER")
        w.writerow([dt.datetime.now(IST).isoformat(timespec="seconds"), d["day"], d["close"],
                    None if d["sma50"] is None else round(d["sma50"], 2), d["ema_up"], d["macd_green"], d["vix"],
                    d["action"], "; ".join(d["reasons"]), d["short"] if enter else "", d["hedge"] if enter else "",
                    d["expiry"], risk, credit, z["lots"] if enter else 0])


def year(y: int) -> None:
    days = [b.day for b in ema_sig.load() if b.day.year == y]
    print(f"\nNifty 50 Trend Put Spread, every up signal in {y} (price only)\n")
    print(f"  {'Day':<12}{'Signal':<12}{'Close':>9}  {'Decision':<24}Why not")
    taken: set[str] = set()
    for day in days:
        d = decide(day, now=day, taken=taken)
        if d["action"].startswith("ENTER"):
            taken.add(str(d["expiry"]))
        if not (d["ema_up"] or d["macd_green"]):
            continue
        sig = "+".join(x for x, on in (("EMA", d["ema_up"]), ("MACD", d["macd_green"])) if on)
        why = "; ".join(r for r in d["reasons"] if not r.startswith("no up signal"))
        print(f"  {day!s:<12}{sig:<12}{d['close']:>9,.0f}  {d['action']:<24}{why}")
    print()


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--day", type=dt.date.fromisoformat, help="decide as of this past day")
    p.add_argument("--offline", action="store_true", help="do not download, use the cached CSVs")
    p.add_argument("--year", type=int, help="list every up signal in this year and the decision")
    p.add_argument("--risk", type=float, default=ema_sig.DEFAULT_RISK, metavar="RUPEES",
                   help="most you accept to lose on this one trade (default 50000)")
    p.add_argument("--credit", type=float, default=0.0, metavar="POINTS", help="premium you will collect, in points")
    a = p.parse_args()
    if not a.offline:
        try:
            ema_sig.refresh()
        except Exception as exc:  # noqa: BLE001 (any download failure means: use the cache, and say so)
            print(f"Could not refresh data ({exc}); using the cached files.", file=sys.stderr)
    if a.year:
        year(a.year)
        return
    d = decide(a.day, now=dt.datetime.now(IST).date())
    show(d, a.risk, a.credit)
    if a.day is None:
        log(d, a.risk, a.credit)


if __name__ == "__main__":
    main()
