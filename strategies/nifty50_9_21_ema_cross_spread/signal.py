"""Nifty 50 9-21 EMA Cross Spread: is it time to enter? (Nifty 50, daily, price only)

Run after 15:30 IST on a trading day:
    python3 strategies/nifty50_9_21_ema_cross_spread/signal.py              refresh data, decide for the latest day
    python3 strategies/nifty50_9_21_ema_cross_spread/signal.py --offline    use the cached CSVs only
    python3 strategies/nifty50_9_21_ema_cross_spread/signal.py --day 2026-11-02 --offline   replay a past day
    python3 strategies/nifty50_9_21_ema_cross_spread/signal.py --history 10 --offline       last 10 signals and outcomes

It only suggests. It sends no orders. Every run adds one line to signal_log.csv (append-only).

THE RULES (from the 2016-2026 tests in research/, see research/FINDINGS.md):
  1. Signal: EMA 9 crosses EMA 21 on Nifty's daily close. Act only on the cross day
     (at the close, or at the next morning's open).
  2. Up cross   -> bull put spread, expiry = next weekly expiry.
        Short put: ATM (nearest 50) or the safer version 2.5% below the close.
        Hedge: buy the put HEDGE_POINTS further down.
  3. Down cross -> bear call spread, expiry = next weekly expiry.
        Short call 2.5% above the close only. Never ATM (won only 37% in the tests).
        Hedge: buy the call HEDGE_POINTS further up.
  4. Skip (NO ENTRY) when India VIX is up more than VIX_JUMP_PCT over 5 trading days,
     or when the data is stale or missing. Tested 2016-2026 (chosen after looking, so weak
     evidence): it skips 19 of 51 down crosses, including the +9.38% Budget-week touch, but 2
     of the 4 down-side touches still pass; on up crosses it skips only 2 of 51.
  5. Hold to expiry. The hedge is the stop: loss can never exceed the spread width minus
     the credit.
Warnings it always shows: event weeks (Budget, RBI policy, elections) are not checked by
code; ATM shorts and expiries under 6 days break AGENTS.md section 1 as it stands today,
so live use needs the owner's rule change and 8 weeks of paper first.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "research"))

from ema_cross import ema, load  # noqa: E402
from filters import build  # noqa: E402
from touch_check import Study, expiry_on_or_after  # noqa: E402

HERE = Path(__file__).parent
DATA = HERE / "data"
DISTANCE_PCT = 2.5
HEDGE_POINTS = 200
STRIKE_STEP = 50
VIX_JUMP_PCT = 10.0
LOG = HERE / "logs" / "signal_log.csv"
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/{}?interval=1d&period1={}&period2={}"


# ---------- data ----------
def fetch(symbol: str, since: dt.date) -> dict[str, list[float]]:
    start = int(dt.datetime.combine(since, dt.time(), IST).timestamp())
    end = int(dt.datetime.now(IST).timestamp()) + 86_400
    req = urllib.request.Request(YAHOO.format(symbol, start, end), headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310 (fixed https host)
        result = json.load(resp)["chart"]["result"][0]
    quote = result["indicators"]["quote"][0]
    out = {}
    for i, t in enumerate(result["timestamp"]):
        row = [quote[k][i] for k in ("open", "high", "low", "close")]
        if None not in row:
            out[dt.datetime.fromtimestamp(t, IST).date().isoformat()] = [round(x, 2) for x in row]
    return out


def refresh() -> None:
    """Add the latest bars to the cached CSVs. Keeps old rows; today's bar may be replaced."""
    since = dt.date.today() - dt.timedelta(days=20)
    nifty, vix = fetch("%5ENSEI", since), fetch("%5EINDIAVIX", since)
    for path, new, cols in ((DATA / "nifty50_daily.csv", nifty, None), (DATA / "india_vix_daily.csv", vix, 3)):
        with open(path) as f:
            reader = csv.reader(f)
            head = next(reader)
            rows = {r[0]: r for r in reader}
        for day, vals in new.items():
            rows[day] = [day, *(vals if cols is None else [vals[cols]])]
        with open(path, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(head)
            w.writerows(rows[k] for k in sorted(rows))


def load_vix() -> dict[dt.date, float]:
    with open(DATA / "india_vix_daily.csv") as f:
        return {dt.date.fromisoformat(r["day"]): float(r["close"]) for r in csv.DictReader(f)}


# ---------- decision ----------
def round_down(x: float) -> int:
    return int(x // STRIKE_STEP * STRIKE_STEP)


def round_up(x: float) -> int:
    return int(-(-x // STRIKE_STEP) * STRIKE_STEP)


def next_expiry(day: dt.date) -> dt.date:
    return expiry_on_or_after(day + dt.timedelta(days=1))


def cross_price(e9: float, e21: float) -> float:
    """The close that would make EMA 9 equal EMA 21 on the next bar."""
    a9, a21 = 2 / 10, 2 / 22
    return ((1 - a21) * e21 - (1 - a9) * e9) / (a9 - a21)


def history_stats() -> dict[str, str]:
    rows = build()
    up = [r for r in rows if r.up]
    down = [r for r in rows if not r.up]
    study = Study(load(), DISTANCE_PCT)
    touched = {}
    for i in study.crosses:
        stop = study.expiry_after(i, 1)
        if stop is not None:
            touched[study.bars[i].day] = study.week(i, i, stop, "expiry").hit is not None

    def safe(rs: list) -> str:
        ok = sum(not touched[r.day] for r in rs)
        return f"{ok} of {len(rs)} ({ok / len(rs):.0%})"

    return {
        "up_atm": f"{sum(r.favour > 0 for r in up)} of {len(up)} ({sum(r.favour > 0 for r in up) / len(up):.0%})",
        "up_far": safe(up),
        "up_worst": f"{max(r.worst for r in up):.2f}%",
        "down_far": safe(down),
        "down_worst": f"{max(r.worst for r in down):.2f}%",
        "years": f"{rows[0].year} to {rows[-1].year}",
    }


def decide(day: dt.date | None, *, now: dt.date) -> dict:
    bars = load()
    if day is not None:
        bars = [b for b in bars if b.day <= day]
    vix = load_vix()
    c = [b.c for b in bars]
    e9, e21 = ema(c, 9), ema(c, 21)
    i = len(bars) - 1
    b = bars[i]
    up_now, up_before = e9[i] > e21[i], e9[i - 1] > e21[i - 1]
    crossed = up_now != up_before
    last_cross = next(j for j in range(i, 0, -1) if (e9[j] > e21[j]) != (e9[j - 1] > e21[j - 1]))
    vix_days = [d for d in sorted(vix) if d <= b.day][-6:]
    vix_change = (vix[vix_days[-1]] / vix[vix_days[0]] - 1) * 100 if len(vix_days) == 6 else None
    out = {
        "day": b.day, "close": b.c, "ema9": e9[i], "ema21": e21[i], "trend": "up" if up_now else "down",
        "crossed": crossed, "last_cross": bars[last_cross].day, "days_since": i - last_cross,
        "cross_at": cross_price(e9[i], e21[i]), "vix": vix.get(b.day), "vix_change": vix_change,
        "reasons": [], "warnings": [],
    }
    # fail closed on stale or missing data (replays of past days are exempt)
    if day is None:
        gap = (now - b.day).days
        weekend_ok = now.weekday() >= 5 and b.day.weekday() == 4 and gap <= 3
        if gap > 1 and not weekend_ok:
            out["reasons"].append(f"data is stale: last bar {b.day}, today {now}")
    if out["vix"] is None:
        out["reasons"].append(f"no India VIX close for {b.day}")
    if not crossed:
        out["reasons"].append(f"no cross today (last cross {out['last_cross']}, {out['days_since']} trading days ago)")
    if vix_change is not None and vix_change > VIX_JUMP_PCT:
        out["reasons"].append(f"India VIX up {vix_change:.1f}% in 5 days (limit {VIX_JUMP_PCT:g}%)")
    out["action"] = "NO ENTRY" if out["reasons"] else ("ENTER: bull put spread" if up_now else "ENTER: bear call spread")
    expiry = next_expiry(b.day)
    out["expiry"] = expiry
    out["days_to_expiry"] = (expiry - b.day).days
    if up_now:
        far = round_down(b.c * (1 - DISTANCE_PCT / 100))
        atm = round(b.c / STRIKE_STEP) * STRIKE_STEP
        out["legs"] = [
            f"Safer: SELL {far} PE, BUY {far - HEDGE_POINTS} PE (short {DISTANCE_PCT}% below)",
            f"ATM:   SELL {atm} PE, BUY {atm - HEDGE_POINTS} PE",
        ]
    else:
        far = round_up(b.c * (1 + DISTANCE_PCT / 100))
        out["legs"] = [f"SELL {far} CE, BUY {far + HEDGE_POINTS} CE (short {DISTANCE_PCT}% above). No ATM calls."]
    out["warnings"] = [
        "Check the calendar: skip Budget, RBI policy, election-result and big-event weeks (not checked by code).",
        f"If {expiry:%a %d %b} is a market holiday, expiry moves to the trading day before.",
        "Under AGENTS.md section 1 today: expiry must be 6+ days away and short delta 0.12 or less. "
        "This setup needs the owner's rule change and 8 weeks of paper trading before real money.",
    ]
    return out


# ---------- output ----------
def show(d: dict, stats: dict) -> None:
    print(f"\nNifty 50 9-21 EMA Cross Spread, {d['day']:%a %d %b %Y}\n")
    print(f"  Close {d['close']:,.2f}   EMA 9 {d['ema9']:,.2f}   EMA 21 {d['ema21']:,.2f}   trend {d['trend'].upper()}")
    vc = "n/a" if d["vix_change"] is None else f"{d['vix_change']:+.1f}% over 5 days"
    print(f"  India VIX {d['vix'] if d['vix'] is not None else 'n/a'} ({vc})")
    print(f"\n  >>> {d['action']} <<<")
    for r in d["reasons"]:
        print(f"      - {r}")
    if d["action"].startswith("ENTER"):
        print(f"\n  Expiry: {d['expiry']:%a %d %b %Y} ({d['days_to_expiry']} calendar days). 1 lot. Hold to expiry; the hedge caps the loss.")
        for leg in d["legs"]:
            print(f"    {leg}")
        print(f"\n  Past results ({stats['years']}, price only, cross close to next expiry):")
        if d["trend"] == "up":
            print(f"    ATM put side: expiry close above the cross close {stats['up_atm']}")
            print(f"    Put {DISTANCE_PCT}% away never touched: {stats['up_far']}; worst move against {stats['up_worst']}")
        else:
            print(f"    Call {DISTANCE_PCT}% away never touched: {stats['down_far']}; worst move against {stats['down_worst']}")
        print("\n  Warnings:")
        for w in d["warnings"]:
            print(f"    - {w}")
    else:
        side = "below" if d["trend"] == "up" else "above"
        flip = "DOWN" if d["trend"] == "up" else "UP"
        print(f"\n  Watch: a close {side} about {d['cross_at']:,.0f} on the next trading day would make a {flip} cross.")
    print()


def log(d: dict) -> None:
    new = not LOG.exists()
    with open(LOG, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["run_at", "bar_day", "close", "ema9", "ema21", "trend", "crossed", "vix", "vix_change_5d", "action", "reasons", "legs", "expiry"])
        w.writerow([dt.datetime.now(IST).isoformat(timespec="seconds"), d["day"], d["close"], round(d["ema9"], 2), round(d["ema21"], 2),
                    d["trend"], d["crossed"], d["vix"], None if d["vix_change"] is None else round(d["vix_change"], 2), d["action"],
                    "; ".join(d["reasons"]), " | ".join(d["legs"]) if d["action"].startswith("ENTER") else "", d["expiry"]])


def history(n: int) -> None:
    rows = build()
    study = Study(load(), DISTANCE_PCT)
    touched = {}
    for i in study.crosses:
        stop = study.expiry_after(i, 1)
        if stop is not None:
            touched[study.bars[i].day] = study.week(i, i, stop, "expiry").hit is not None
    print(f"\nLast {n} signals (price only, cross close to next weekly expiry):\n")
    print(f"  {'Cross day':<12}{'Signal':<26}{'Move against':>13}  {f'{DISTANCE_PCT}% short':<14}{'ATM (put side only)'}")
    for r in rows[-n:]:
        sig = "up: bull put spread" if r.up else "down: bear call spread"
        far = "touched" if touched[r.day] else "safe"
        atm = ("won" if r.favour > 0 else "lost") if r.up else "not traded"
        print(f"  {r.day!s:<12}{sig:<26}{r.worst:>12.2f}%  {far:<14}{atm}")
    print()


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--day", type=dt.date.fromisoformat, help="decide as of this past day")
    p.add_argument("--offline", action="store_true", help="do not download, use the cached CSVs")
    p.add_argument("--history", type=int, metavar="N", help="show the last N signals and outcomes")
    a = p.parse_args()
    if not a.offline:
        try:
            refresh()
        except Exception as exc:  # noqa: BLE001 (any download failure means: use the cache, and say so)
            print(f"Could not refresh data ({exc}); using the cached files.", file=sys.stderr)
    if a.history:
        history(a.history)
        return
    d = decide(a.day, now=dt.datetime.now(IST).date())
    show(d, history_stats())
    if a.day is None:
        log(d)


if __name__ == "__main__":
    main()
