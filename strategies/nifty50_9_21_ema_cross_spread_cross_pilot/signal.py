"""Cross Pilot (Nifty 50 9-21 EMA Cross Spread): is it time to enter? (Nifty 50, daily, price only)

Run after 15:30 IST on a trading day:
    python3 strategies/nifty50_9_21_ema_cross_spread_cross_pilot/signal.py              refresh data, decide for the latest day
    python3 strategies/nifty50_9_21_ema_cross_spread_cross_pilot/signal.py --offline    use the cached CSVs only
    python3 strategies/nifty50_9_21_ema_cross_spread_cross_pilot/signal.py --day 2026-11-02 --offline   replay a past day
    python3 strategies/nifty50_9_21_ema_cross_spread_cross_pilot/signal.py --history 10 --offline       last 10 signals and outcomes
    python3 strategies/nifty50_9_21_ema_cross_spread_cross_pilot/signal.py --risk 100000                size for a Rs 1 L worst case

It only suggests. It sends no orders. Every run adds one line to signal_log.csv (append-only).

THE RULES (from the 2016-2026 tests in research/, see research/FINDINGS.md):
  1. Signal: EMA 9 crosses EMA 21 on Nifty's daily close. Act only on the cross day
     (at the close, or at the next morning's open).
  2. Up cross   -> bull put spread, expiry = next weekly expiry.
        Short put: ATM (nearest 50) or the safer version 2.5% below the close.
        Hedge: buy the put HEDGE_POINTS further down.
  2b. Up cross only when Nifty closes ABOVE its 50-day average (SMA 50). In 2016-2026 put
     signals below it lost far more often (2016-21: 32% vs 9%; 2022-26: 16% vs 9%); see
     strategies/portfolio_2026/loser_check.py. Chosen from 10 checks, so weak evidence.
  3. Down cross -> NO ENTRY by default. Call spreads on down signals lost money in 5 of 11
     years (strategies/portfolio_2026/README.md). --allow-calls shows the old bear call
     spread: short call 2.5% above the close, hedge HEDGE_POINTS further up. Never ATM.
  4. Skip (NO ENTRY) when India VIX is up more than VIX_JUMP_PCT over 5 trading days,
     or when the data is stale or missing. Tested 2016-2026 (chosen after looking, so weak
     evidence): it skips 19 of 51 down crosses, including the +9.38% Budget-week touch, but 2
     of the 4 down-side touches still pass; on up crosses it skips only 2 of 51.
  5. Hold to expiry. The hedge is the stop: loss can never exceed the spread width minus
     the credit.
  6. Size: lots = --risk (the most you accept to lose on this one trade, default Rs 50,000,
     the GOAL.md weekly limit) / (spread width x lot size). With --credit PTS the credit is
     taken off the width. Without it, the full width is used (a little safer).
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
PLAN_PCT = 1.0  # strike distance used in the sizing study (strategies/portfolio_2026)
SMA_DAYS = 50
LOT_SIZE = 65
DEFAULT_RISK = 50_000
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


def size_lots(risk: float, credit: float = 0.0, width: int = HEDGE_POINTS, lot: int = LOT_SIZE) -> dict:
    """Lots so that a full loss (width minus credit, times units) stays within `risk` rupees."""
    per_lot = max(width - credit, 1.0) * lot
    lots = int(risk // per_lot)
    return {"lots": lots, "units": lots * lot, "per_lot": per_lot, "worst": lots * per_lot,
            "profit": lots * credit * lot}


def sizing_lines(z: dict, credit: float) -> list[str]:
    if z["lots"] == 0:
        return [f"Size: 0 lots. One lot can lose Rs {z['per_lot']:,.0f}, more than your --risk."]
    out = [f"Size: {z['lots']} lots ({z['units']:,} units). Worst case if Nifty ends past the hedge: "
           f"-Rs {z['worst']:,.0f} (Rs {z['per_lot']:,.0f} per lot)."]
    if credit:
        out.append(f"      Most it can make: +Rs {z['profit']:,.0f} before charges ({credit:g} points collected).")
    else:
        out.append("      Add --credit POINTS (the premium you will collect) for an exact figure.")
    return out


def sma(values: list[float], n: int) -> float | None:
    return sum(values[-n:]) / n if len(values) >= n else None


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


def decide(day: dt.date | None, *, now: dt.date, allow_calls: bool = False) -> dict:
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
        "sma50": sma(c, SMA_DAYS),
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
    if crossed and up_now and out["sma50"] is not None and b.c < out["sma50"]:
        out["reasons"].append(f"Nifty {b.c:,.0f} is below its {SMA_DAYS}-day average {out['sma50']:,.0f} (losers were twice as common)")
    if crossed and not up_now and not allow_calls:
        out["reasons"].append("down cross: call spreads not traded (lost money in 5 of 11 years; --allow-calls to see one)")
    if vix_change is not None and vix_change > VIX_JUMP_PCT:
        out["reasons"].append(f"India VIX up {vix_change:.1f}% in 5 days (limit {VIX_JUMP_PCT:g}%)")
    out["action"] = "NO ENTRY" if out["reasons"] else ("ENTER: bull put spread" if up_now else "ENTER: bear call spread")
    expiry = next_expiry(b.day)
    out["expiry"] = expiry
    out["days_to_expiry"] = (expiry - b.day).days
    if up_now:
        far = round_down(b.c * (1 - DISTANCE_PCT / 100))
        plan = round_down(b.c * (1 - PLAN_PCT / 100))
        out["legs"] = [
            f"Plan:  SELL {plan} PE, BUY {plan - HEDGE_POINTS} PE (short {PLAN_PCT:g}% below, the sizing study)",
            f"Safer: SELL {far} PE, BUY {far - HEDGE_POINTS} PE (short {DISTANCE_PCT}% below)",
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
def show(d: dict, stats: dict, risk: float = DEFAULT_RISK, credit: float = 0.0) -> None:
    print(f"\nCross Pilot (Nifty 50 9-21 EMA Cross Spread), {d['day']:%a %d %b %Y}\n")
    print(f"  Close {d['close']:,.2f}   EMA 9 {d['ema9']:,.2f}   EMA 21 {d['ema21']:,.2f}   trend {d['trend'].upper()}")
    vc = "n/a" if d["vix_change"] is None else f"{d['vix_change']:+.1f}% over 5 days"
    print(f"  India VIX {d['vix'] if d['vix'] is not None else 'n/a'} ({vc})")
    if d["sma50"] is not None:
        side = "above" if d["close"] >= d["sma50"] else "BELOW"
        print(f"  50-day average {d['sma50']:,.2f} (close is {side} it)")
    print(f"\n  >>> {d['action']} <<<")
    for r in d["reasons"]:
        print(f"      - {r}")
    if d["action"].startswith("ENTER"):
        print(f"\n  Expiry: {d['expiry']:%a %d %b %Y} ({d['days_to_expiry']} calendar days). Hold to expiry; the hedge caps the loss.")
        for leg in d["legs"]:
            print(f"    {leg}")
        print()
        for line in sizing_lines(size_lots(risk, credit), credit):
            print(f"  {line}")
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
    p.add_argument("--risk", type=float, default=DEFAULT_RISK, metavar="RUPEES",
                   help="most you accept to lose on this one trade (default 50000)")
    p.add_argument("--credit", type=float, default=0.0, metavar="POINTS", help="premium you will collect, in points")
    p.add_argument("--allow-calls", action="store_true", help="show a bear call spread on down crosses")
    a = p.parse_args()
    if not a.offline:
        try:
            refresh()
        except Exception as exc:  # noqa: BLE001 (any download failure means: use the cache, and say so)
            print(f"Could not refresh data ({exc}); using the cached files.", file=sys.stderr)
    if a.history:
        history(a.history)
        return
    d = decide(a.day, now=dt.datetime.now(IST).date(), allow_calls=a.allow_calls)
    show(d, history_stats(), a.risk, a.credit)
    if a.day is None:
        log(d)


if __name__ == "__main__":
    main()
