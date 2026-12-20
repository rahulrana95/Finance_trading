"""Green Flip (Nifty 50 MACD Flip Spread): is it time to enter? (Nifty 50, daily, price only)

Run after 15:30 IST on a trading day (or around 15:15 with --at PRICE to check a likely close):
    python3 strategies/nifty50_macd_flip_spread_green_flip/signal.py              refresh data, decide for the latest day
    python3 strategies/nifty50_macd_flip_spread_green_flip/signal.py --offline    use the cached CSVs only
    python3 strategies/nifty50_macd_flip_spread_green_flip/signal.py --day 2026-10-13 --offline   replay a past day
    python3 strategies/nifty50_macd_flip_spread_green_flip/signal.py --history 10 --offline       last 10 flips and outcomes
    python3 strategies/nifty50_macd_flip_spread_green_flip/signal.py --risk 100000 --credit 20     size for a Rs 1 L worst case

It only suggests. It sends no orders. Every live run adds one line to logs/signal_log.csv
(append-only).

THE RULES (from the 2016-2026 tests in research/, see results/results_close_2016_2026.md):
  1. Signal: the daily MACD (12, 26, 9) histogram bar CLOSES green after a red bar
     (red -> green flip). Act only at that day's close. Intraday flips are not enough:
     in 2026, 9 of 23 morning flips closed back (false starts).
  2. Green flip -> bull put spread, expiry = next weekly expiry.
        Short put: 1% below the close (the plan from the sizing study in
        strategies/portfolio_2026) or 2% below (safer).
        Hedge: buy the put HEDGE_POINTS further down.
     2016-2026: the 2% level was never touched in 97 of 103 flips (94%); the ATM put
     side finished on our side 65 of 103 (63%); worst move against 4.65% (31 Mar 2020).
  2b. Only when Nifty closes ABOVE its 50-day average (SMA 50). In 2016-2026 put signals
     below it lost far more often (2016-21: 32% vs 9%; 2022-26: 16% vs 9%); see
     strategies/portfolio_2026/loser_check.py. Chosen from 10 checks, so weak evidence.
  3. Red flip (green -> red) -> NO ENTRY. Bear call spreads on red flips lost money in
     the tests: on our side only 50 of 104 (48%), average -0.23%, worst 9.25%
     (19 Sep 2019, corporate tax cut).
  4. NO ENTRY when the data is stale or missing (fail closed).
  5. Hold to expiry. The hedge is the stop: loss can never exceed the spread width minus
     the credit.
  6. Size: lots = --risk (the most you accept to lose on this one trade, default Rs 50,000,
     the GOAL.md weekly limit) / ((width - --credit) x lot size).
Warnings it always shows: event weeks (Budget, RBI policy, elections) are not checked by
code; ATM shorts and expiries under 6 days break AGENTS.md section 1 as it stands today,
so live use needs the owner's rule change and 8 weeks of paper first.

Data: shares the cached Nifty and India VIX files of the 9-21 EMA Cross Spread folder.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EMA_DIR = HERE.parent / "nifty50_9_21_ema_cross_spread_cross_pilot"
sys.path.insert(0, str(HERE / "research"))
sys.path.insert(0, str(EMA_DIR / "research"))

from ema_cross import Bar, ema, load  # noqa: E402
from macd_flip import trades_for  # noqa: E402


def _ema_signal():
    """The EMA strategy's signal module (data refresh + VIX loader), loaded by file path."""
    spec = importlib.util.spec_from_file_location("ema_cross_signal", EMA_DIR / "signal.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


shared = _ema_signal()

DISTANCE_PCT = 2.0
PLAN_PCT = 1.0
HEDGE_POINTS = 200
STRIKE_STEP = 50
FIRST_YEAR = 2016
LOG = HERE / "logs" / "signal_log.csv"
IST = shared.IST
A12, A26 = 2 / 13, 2 / 27


# ---------- MACD ----------
def macd(closes: list[float]) -> tuple[list, list, list, list]:
    """EMA 12, EMA 26, signal line and histogram, as TradingView / Groww compute them."""
    e12, e26 = ema(closes, 12), ema(closes, 26)
    line = [None if e26[i] is None else e12[i] - e26[i] for i in range(len(closes))]
    k = next(i for i, v in enumerate(line) if v is not None)
    sig = [None] * k + ema(line[k:], 9)
    hist = [None if sig[i] is None else line[i] - sig[i] for i in range(len(closes))]
    return e12, e26, sig, hist


def flip_price(e12: float, e26: float, sig: float) -> float:
    """The next close at which the next histogram bar is exactly 0 (above it: green, below: red)."""
    return (sig - (1 - A12) * e12 + (1 - A26) * e26) / (A12 - A26)


# ---------- decision ----------
def decide(day: dt.date | None, *, now: dt.date, at: float | None = None) -> dict:  # noqa: C901
    bars = load()
    if day is not None:
        bars = [b for b in bars if b.day <= day]
    if at is not None:  # "what if today closes at this price?" (a 15:15 check)
        today = now if day is None else day
        if bars[-1].day == today:
            bars = bars[:-1]
        bars = [*bars, Bar(today, at, at, at, at)]
    vix = shared.load_vix()
    c = [b.c for b in bars]
    e12, e26, sig, hist = macd(c)
    i = len(bars) - 1
    b = bars[i]
    green, green_before = hist[i] > 0, hist[i - 1] > 0
    last = next(j for j in range(i, 0, -1) if (hist[j] > 0) != (hist[j - 1] > 0))
    out = {
        "day": b.day, "close": b.c, "what_if": at is not None, "hist": hist[i], "hist_before": hist[i - 1],
        "colour": "green" if green else "red", "flipped": green != green_before,
        "last_flip": bars[last].day, "days_since": i - last, "vix": vix.get(b.day),
        "next_flip_at": flip_price(e12[i], e26[i], sig[i]), "reasons": [], "warnings": [], "legs": [],
        "sma50": shared.sma(c, shared.SMA_DAYS),
    }
    if day is None and at is None:
        gap = (now - b.day).days
        weekend_ok = now.weekday() >= 5 and b.day.weekday() == 4 and gap <= 3
        if gap > 1 and not weekend_ok:
            out["reasons"].append(f"data is stale: last bar {b.day}, today {now}")
    if not out["flipped"]:
        out["reasons"].append(f"no flip today (bar still {out['colour']}; last flip {out['last_flip']}, "
                              f"{out['days_since']} trading days ago)")
    elif not green:
        out["reasons"].append("red flip: not traded (bear call spreads on red flips lost money in 2016-2026)")
    elif out["sma50"] is not None and b.c < out["sma50"]:
        out["reasons"].append(f"Nifty {b.c:,.0f} is below its {shared.SMA_DAYS}-day average {out['sma50']:,.0f} "
                              "(losers were twice as common)")
    out["action"] = "NO ENTRY" if out["reasons"] else "ENTER: bull put spread"
    expiry = shared.next_expiry(b.day)
    out["expiry"] = expiry
    out["days_to_expiry"] = (expiry - b.day).days
    far = shared.round_down(b.c * (1 - DISTANCE_PCT / 100))
    plan = shared.round_down(b.c * (1 - PLAN_PCT / 100))
    out["legs"] = [
        f"Plan:  SELL {plan} PE, BUY {plan - HEDGE_POINTS} PE (short {PLAN_PCT:g}% below, the sizing study)",
        f"Safer: SELL {far} PE, BUY {far - HEDGE_POINTS} PE (short {DISTANCE_PCT:g}% below)",
    ]
    out["warnings"] = [
        "Check the calendar: skip Budget, RBI policy, election-result and big-event weeks (not checked by code).",
        f"If {expiry:%a %d %b} is a market holiday, expiry moves to the trading day before.",
        "Under AGENTS.md section 1 today: expiry must be 6+ days away and short delta 0.12 or less. "
        "This setup needs the owner's rule change and 8 weeks of paper trading before real money.",
    ]
    if out["days_to_expiry"] <= 1:
        out["warnings"].insert(0, "Expiry is the next trading day: a 1-day hold, very little premium.")
    return out


def past_greens() -> list:
    """Every close-entry green flip from FIRST_YEAR to the latest finished expiry."""
    last_year = load()[-1].day.year
    return [t for y in range(FIRST_YEAR, last_year + 1) for t in trades_for(y)[0] if t.kind == "close" and t.bull]


def history_stats() -> dict[str, str]:
    g = past_greens()
    won = sum(t.won for t in g)
    safe = sum(t.worst < DISTANCE_PCT for t in g)
    return {
        "years": f"{FIRST_YEAR} to {g[-1].day.year}",
        "atm": f"{won} of {len(g)} ({won / len(g):.0%})",
        "far": f"{safe} of {len(g)} ({safe / len(g):.0%})",
        "worst": f"{max(t.worst for t in g):.2f}%",
    }


# ---------- output ----------
def show(d: dict, stats: dict, risk: float = shared.DEFAULT_RISK, credit: float = 0.0) -> None:
    tag = "  (WHAT IF it closes here)" if d["what_if"] else ""
    print(f"\nGreen Flip (Nifty 50 MACD Flip Spread), {d['day']:%a %d %b %Y}{tag}\n")
    dot = "🟢" if d["colour"] == "green" else "🔴"
    print(f"  Close {d['close']:,.2f}   MACD histogram {d['hist']:+.1f} {dot} (yesterday {d['hist_before']:+.1f})")
    print(f"  India VIX {d['vix'] if d['vix'] is not None else 'n/a'}")
    if d["sma50"] is not None:
        side = "above" if d["close"] >= d["sma50"] else "BELOW"
        print(f"  50-day average {d['sma50']:,.2f} (close is {side} it)")
    print(f"\n  >>> {d['action']} <<<")
    for r in d["reasons"]:
        print(f"      - {r}")
    if d["action"].startswith("ENTER"):
        print(f"\n  Expiry: {d['expiry']:%a %d %b %Y} ({d['days_to_expiry']} calendar days). 1 lot. "
              "Hold to expiry; the hedge caps the loss.")
        for leg in d["legs"]:
            print(f"    {leg}")
        print()
        for line in shared.sizing_lines(shared.size_lots(risk, credit), credit):
            print(f"  {line}")
        print(f"\n  Past results ({stats['years']}, price only, flip close to next expiry):")
        print(f"    ATM put side: expiry close above the flip close {stats['atm']}")
        print(f"    Put {DISTANCE_PCT:g}% away never touched: {stats['far']}; worst move against {stats['worst']}")
        print("\n  Warnings:")
        for w in d["warnings"]:
            print(f"    - {w}")
    else:
        p = d["next_flip_at"]
        move = (p / d["close"] - 1) * 100
        if d["flipped"] and d["colour"] == "green":
            print("\n  Green flip today, but blocked by the rule above.")
        elif d["colour"] == "red":
            print(f"\n  Watch: a close above about {p:,.0f} ({move:+.1f}%) on the next trading day turns the bar GREEN (entry).")
        else:
            print(f"\n  Bar is green (no new flip). A close below about {p:,.0f} ({move:+.1f}%) turns it red (not traded).")
    print()


def log(d: dict) -> None:
    new = not LOG.exists()
    LOG.parent.mkdir(exist_ok=True)
    with open(LOG, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["run_at", "bar_day", "close", "hist", "hist_before", "colour", "flipped", "vix",
                        "action", "reasons", "legs", "expiry"])
        w.writerow([dt.datetime.now(IST).isoformat(timespec="seconds"), d["day"], d["close"], round(d["hist"], 2),
                    round(d["hist_before"], 2), d["colour"], d["flipped"], d["vix"], d["action"], "; ".join(d["reasons"]),
                    " | ".join(d["legs"]) if d["action"].startswith("ENTER") else "", d["expiry"]])


def history(n: int) -> None:
    print(f"\nLast {n} green flips (price only, flip close to next weekly expiry):\n")
    print(f"  {'Flip day':<12}{'Close':>9}  {'Expiry':<11}{'Move against':>13}  {f'{DISTANCE_PCT:g}% put':<10}ATM put side")
    for t in past_greens()[-n:]:
        far = "touched" if t.worst >= DISTANCE_PCT else "safe"
        print(f"  {t.day!s:<12}{t.entry:>9,.0f}  {t.expiry!s:<11}{t.worst:>12.2f}%  {far:<10}"
              f"{'won' if t.won else 'lost'} ({t.result:+.2f}%)")
    print()


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--day", type=dt.date.fromisoformat, help="decide as of this past day")
    p.add_argument("--at", type=float, metavar="PRICE", help="what if the day closes at PRICE (a 15:15 check; not logged)")
    p.add_argument("--offline", action="store_true", help="do not download, use the cached CSVs")
    p.add_argument("--history", type=int, metavar="N", help="show the last N green flips and outcomes")
    p.add_argument("--risk", type=float, default=shared.DEFAULT_RISK, metavar="RUPEES",
                   help="most you accept to lose on this one trade (default 50000)")
    p.add_argument("--credit", type=float, default=0.0, metavar="POINTS", help="premium you will collect, in points")
    a = p.parse_args()
    if not a.offline:
        try:
            shared.refresh()
        except Exception as exc:  # noqa: BLE001 (any download failure means: use the cache, and say so)
            print(f"Could not refresh data ({exc}); using the cached files.", file=sys.stderr)
    if a.history:
        history(a.history)
        return
    d = decide(a.day, now=dt.datetime.now(IST).date(), at=a.at)
    show(d, history_stats(), a.risk, a.credit)
    if a.day is None and a.at is None:
        log(d)


if __name__ == "__main__":
    main()
