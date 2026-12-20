"""Nifty 50 daily: what happens after EMA 9 crosses EMA 21 (2026).

Run:  python3 ema_cross.py            (reads ../data/nifty50_daily.csv)

No look-ahead: a cross is known only at the close of the day it happens, so the
two entries tested are that day's close and the next day's open. EMAs are the
TradingView kind (seeded with a simple average), warmed up on 2025 bars.

For every cross it measures two windows, from entry:
  A) until the next Tuesday (Nifty weekly expiry; the day before if a holiday)
  B) until the EMAs cross back (exit at that day's close)
"Against" = deepest move against the cross direction (below entry for an up
cross, above entry for a down cross); "with" = best move in its favour.
"""
from __future__ import annotations

import csv
import datetime as dt
import statistics as st
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE.parent / "data"
YEAR = "2026"


@dataclass
class Bar:
    day: dt.date
    o: float
    h: float
    l: float  # noqa: E741
    c: float


def load() -> list[Bar]:
    with open(DATA / "nifty50_daily.csv") as f:
        return [Bar(dt.date.fromisoformat(r["day"]), float(r["open"]), float(r["high"]), float(r["low"]), float(r["close"])) for r in csv.DictReader(f)]


def ema(values: list[float], n: int) -> list[float | None]:
    out: list[float | None] = [None] * len(values)
    k = 2 / (n + 1)
    prev = sum(values[:n]) / n
    out[n - 1] = prev
    for i in range(n, len(values)):
        prev = values[i] * k + prev * (1 - k)
        out[i] = prev
    return out


def next_tuesday(day: dt.date) -> dt.date:
    return day + dt.timedelta(days=(1 - day.weekday()) % 7 or 7)


def window(bars: list[Bar], first: int, last: int, entry: float, up: bool) -> dict[str, float]:
    span = bars[first : last + 1]
    low, high = min(b.l for b in span), max(b.h for b in span)
    sign = 1 if up else -1
    against = (low / entry - 1) * 100 if up else (high / entry - 1) * 100
    with_ = (high / entry - 1) * 100 if up else (low / entry - 1) * 100
    return {
        "against": sign * min(0.0, sign * against),  # 0 if it never went against
        "with": with_,
        "end": (bars[last].c / entry - 1) * 100,
        "back_to_entry": low <= entry if up else high >= entry,
    }


def main() -> None:
    bars = load()
    closes = [b.c for b in bars]
    e9, e21 = ema(closes, 9), ema(closes, 21)
    crosses = []
    for i in range(1, len(bars)):
        if e21[i - 1] is None:
            continue
        before, now = e9[i - 1] - e21[i - 1], e9[i] - e21[i]
        if before <= 0 < now or before >= 0 > now:
            crosses.append((i, now > 0))
    crosses = [x for x in crosses if bars[x[0]].day.isoformat().startswith(YEAR)]
    all_cross_idx = [i for i, _ in crosses]
    rows = []
    for n, (i, up) in enumerate(crosses):
        back = all_cross_idx[n + 1] if n + 1 < len(crosses) else None
        tue = next_tuesday(bars[i].day)
        t_idx = max(j for j in range(i, len(bars)) if bars[j].day <= tue) if i + 1 < len(bars) else i
        row = {"day": bars[i].day, "up": up, "close": bars[i].c, "e9": e9[i], "e21": e21[i], "tue": bars[t_idx].day, "tue_done": bars[-1].day >= tue}
        for entry_name, entry, start in (("close", bars[i].c, i + 1), ("open", bars[i + 1].o if i + 1 < len(bars) else None, i + 1)):
            if entry is None or start >= len(bars):
                continue
            row[f"{entry_name}_entry"] = entry
            if t_idx >= start:
                row[f"{entry_name}_tue"] = window(bars, start, t_idx, entry, up)
            end = back if back is not None else len(bars) - 1
            if end >= start:
                row[f"{entry_name}_cross"] = window(bars, start, end, entry, up)
        row["back_day"] = bars[back].day if back is not None else None
        row["days"] = (back - i) if back is not None else len(bars) - 1 - i
        row["cal_days"] = ((bars[back].day if back is not None else bars[-1].day) - bars[i].day).days
        rows.append(row)
    report(rows, bars[-1].day)


def f(v: float) -> str:
    return f"{v:+.2f}%"


def report(rows: list[dict], last: dt.date) -> None:
    print(f"# Nifty 50 daily, EMA 9 / EMA 21 crosses in {YEAR} (data to {last})\n")
    for entry in ("close", "open"):
        label = "close of the cross day" if entry == "close" else "next day's open"
        print(f"## Entry at the {label}\n")
        print("| Cross day | Dir | Entry | Next Tue | Against till Tue | With till Tue | At Tue close | Came back to entry? | Cross back | Days | Against till cross back | With till cross back | At cross back |")
        print("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
        for r in rows:
            t, c = r.get(f"{entry}_tue"), r.get(f"{entry}_cross")
            if f"{entry}_entry" not in r:
                continue
            tue = f"{f(t['against'])} | {f(t['with'])} | {f(t['end'])}{'' if r['tue_done'] else ' (so far)'} | {'yes' if t['back_to_entry'] else 'no'}" if t else "– | – | – | –"
            back = r["back_day"].isoformat() if r["back_day"] else "open"
            cr = f"{f(c['against'])} | {f(c['with'])} | {f(c['end'])}{'' if r['back_day'] else ' (so far)'}" if c else "– | – | –"
            print(f"| {r['day']} | {'up' if r['up'] else 'down'} | {r[f'{entry}_entry']:,.2f} | {r['tue']} | {tue} | {back} | {r['days']} | {cr} |")
        print()
        for up in (True, False):
            done = [r for r in rows if r["up"] == up and r["back_day"] and r.get(f"{entry}_cross")]
            weeks = [r for r in rows if r["up"] == up and r["tue_done"] and r.get(f"{entry}_tue")]
            name = "Up crosses (EMA 9 above 21)" if up else "Down crosses (EMA 9 below 21)"
            if not done and not weeks:
                continue
            print(f"**{name}** — {len(weeks)} with a finished Tuesday window, {len(done)} finished by a cross back")
            if weeks:
                ag = [r[f"{entry}_tue"]["against"] for r in weeks]
                en = [r[f"{entry}_tue"]["end"] for r in weeks]
                came = sum(r[f"{entry}_tue"]["back_to_entry"] for r in weeks)
                print(f"- Till next Tuesday: against avg {f(st.mean(ag))}, median {f(st.median(ag))}, worst {f(min(ag) if up else max(ag))}; Tuesday close avg {f(st.mean(en))}; came back to entry {came} of {len(weeks)}")
            if done:
                ag = [r[f"{entry}_cross"]["against"] for r in done]
                w = [r[f"{entry}_cross"]["with"] for r in done]
                en = [r[f"{entry}_cross"]["end"] for r in done]
                right = sum((e > 0) == up for e in en)
                print(f"- Till cross back: against avg {f(st.mean(ag))}, worst {f(min(ag) if up else max(ag))}; best in favour avg {f(st.mean(w))}; at cross back avg {f(st.mean(en))} (in its favour {right} of {len(done)}); held avg {st.mean(r['days'] for r in done):.1f} trading days ({st.mean(r['cal_days'] for r in done):.0f} calendar)")
            print()


if __name__ == "__main__":
    main()
