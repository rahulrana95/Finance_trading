"""Readable yearly report for the EMA 9/21 cross on Nifty 50 (price only).

Run:  python3 report.py [distance_pct]      writes ../results/report.md

Option A: from the cross day's close until the EMAs cross again.
Option B: from the cross day's close until the next weekly expiry
          (Thursday until 31 Aug 2025, Tuesday after; a holiday moves it a day earlier).
"Against" = how far price went the wrong way: below the cross close after an up cross,
above it after a down cross, using daily lows and highs from the next day on.
"Safe" = the move against never reached DISTANCE_PCT.
"""
from __future__ import annotations

import statistics as st
import sys
from pathlib import Path

from touch_check import Study
from ema_cross import load

HERE = Path(__file__).parent
RESULTS = HERE.parent / "results"
FIRST, LAST = 2016, 2026


def main() -> None:
    dist = float(sys.argv[1]) if len(sys.argv) > 1 else 2.5
    s = Study(load(), dist)
    rows = {"A": [], "B": []}
    for n, i in enumerate(s.crosses):
        day = s.bars[i].day
        if not FIRST <= day.year <= LAST:
            continue
        back = s.crosses[n + 1] if n + 1 < len(s.crosses) else None
        a = s.week(i, i, back if back is not None else len(s.bars) - 1, "cross back" if back is not None else "so far")
        a.days = (back - i) if back is not None else len(s.bars) - 1 - i
        rows["A"].append(a)
        stop = s.expiry_after(i, 1)
        if stop is not None:
            b = s.week(i, i, stop, "expiry")
            b.days = stop - i
            rows["B"].append(b)
    out = [f"# Nifty 50 EMA 9/21 cross: how far price went against you ({FIRST} to {LAST})\n",
           f"Price only. Safe = price never moved {dist}% against the cross close. Data to {s.bars[-1].day}.\n",
           "- **Option A**: from the cross until the EMAs cross again.",
           "- **Option B**: from the cross until the next weekly expiry.\n",
           "Up cross: \"against\" is a fall below the cross close. Down cross: a rise above it.\n"]
    titles = {"A": "Option A: until the EMAs cross again", "B": "Option B: until the next weekly expiry"}
    for k in ("A", "B"):
        out.append(f"## {titles[k]}\n")
        out.append("| Year | Crosses | Safe | Touched | Average move against | Worst move against | Average days held |")
        out.append("|---|---|---|---|---|---|---|")
        done_all = []
        for y in range(FIRST, LAST + 1):
            done = [w for w in rows[k] if w.cross.year == y and w.ends_by != "so far"]
            done_all += done
            out.append(line(str(y), done))
        out.append(line("**All**", done_all, bold=True))
        out.append("")
    out.append("## Every cross\n")
    out.append(f"Against = worst move the wrong way. ✅ safe, ❌ touched {dist}%.\n")
    for y in range(FIRST, LAST + 1):
        out.append(f"### {y}\n")
        out.append("| Cross day | Direction | Cross close | A: until cross again | A: cross again on | B: until next expiry | B: expiry |")
        out.append("|---|---|---|---|---|---|---|")
        bmap = {w.cross: w for w in rows["B"]}
        for a in [w for w in rows["A"] if w.cross.year == y]:
            b = bmap.get(a.cross)
            av = f"{mark(a)} {a.worst:+.2f}%" + (" (so far)" if a.ends_by == "so far" else "")
            bv = f"{mark(b)} {b.worst:+.2f}%" if b else "not yet"
            out.append(f"| {a.cross:%d %b} | {'⬆ up' if a.up else '⬇ down'} | {a.entry:,.0f} | {av} | {'still open' if a.ends_by == 'so far' else f'{a.end:%d %b %Y}'} | {bv} | {f'{b.end:%d %b}' if b else ''} |")
        out.append("")
    (RESULTS / "report.md").write_text("\n".join(out))


def mark(w) -> str:
    return "❌" if w.hit else "✅"


def line(label: str, done: list, bold: bool = False) -> str:
    if not done:
        return f"| {label} | 0 | | | | | |"
    safe = sum(w.hit is None for w in done)
    against = [abs(w.worst) for w in done]
    worst = max(done, key=lambda w: abs(w.worst))
    b = "**" if bold else ""
    return (f"| {label} | {len(done)} | {b}{safe} ({safe / len(done):.0%}){b} | {len(done) - safe} | {st.mean(against):.2f}% | "
            f"{abs(worst.worst):.2f}% ({'up' if worst.up else 'down'} cross, {worst.cross:%d %b}) | {st.mean(w.days for w in done):.1f} |")


if __name__ == "__main__":
    main()
