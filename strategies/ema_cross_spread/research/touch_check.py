"""Price-only check: after an EMA 9/21 cross on Nifty daily, did price ever touch a level
DISTANCE_PCT away against the cross (below for an up cross, above for a down cross)?

Run:  python3 touch_check.py [distance_pct] [year ...]     e.g.  python3 touch_check.py 2.5 2024 2025 2026

Uses ../data/nifty50_daily.csv only (no option prices). Bars from the year before warm up the EMAs.
"Touch" = a day's low (up cross) or high (down cross) reached the level, checked from the
day after the entry close. The idea behind it: sell an option at that level, and it is
safe if price never gets there.

  A   level from the cross day's close, watched until the next weekly expiry
  A6  same, until the first weekly expiry at least 6 days away (today's rule)
  B   level reset at every weekly expiry from that day's close, until the EMAs cross back

Weekly expiry: Thursday until 31 Aug 2025, Tuesday from 1 Sep 2025. A holiday expiry
moves to the trading day before it.
"""

from __future__ import annotations

import datetime as dt
import sys
from dataclasses import dataclass

from ema_cross import Bar, ema, load

TUESDAY_FROM = dt.date(2025, 9, 1)


def expiry_on_or_after(day: dt.date) -> dt.date:
    for k in range(8):
        x = day + dt.timedelta(days=k)
        if x.weekday() == (1 if x >= TUESDAY_FROM else 3):
            return x
    raise AssertionError(day)  # pragma: no cover


@dataclass
class Week:
    cross: dt.date
    up: bool
    start: dt.date
    entry: float
    level: float
    end: dt.date
    ends_by: str  # "expiry", "cross back" or "so far"
    worst: float
    hit: dt.date | None


class Study:
    def __init__(self, bars: list[Bar], distance: float) -> None:
        self.bars, self.distance = bars, distance
        closes = [b.c for b in bars]
        e9, e21 = ema(closes, 9), ema(closes, 21)
        self.up = [None if e21[i] is None else e9[i] > e21[i] for i in range(len(bars))]
        self.crosses = [i for i in range(1, len(bars)) if self.up[i - 1] is not None and self.up[i] != self.up[i - 1]]

    def last_index_on_or_before(self, day: dt.date) -> int:
        return max(j for j in range(len(self.bars)) if self.bars[j].day <= day)

    def expiry_after(self, start: int, min_days: int) -> int | None:
        """Index of the first weekly expiry that ends after bar `start`, None if not reached yet."""
        candidate = expiry_on_or_after(self.bars[start].day + dt.timedelta(days=min_days))
        while True:
            if candidate > self.bars[-1].day:
                return None
            stop = self.last_index_on_or_before(candidate)
            if stop > start:
                return stop
            candidate = expiry_on_or_after(candidate + dt.timedelta(days=1))

    def week(self, cross: int, start: int, stop: int, ends_by: str) -> Week:
        up, entry = bool(self.up[cross]), self.bars[start].c
        level = entry * (1 - self.distance / 100) if up else entry * (1 + self.distance / 100)
        worst, hit = 0.0, None
        for b in self.bars[start + 1 : stop + 1]:
            move = (b.l / entry - 1) * 100 if up else (b.h / entry - 1) * 100
            worst = min(worst, move) if up else max(worst, move)
            if hit is None and (b.l <= level if up else b.h >= level):
                hit = b.day
        return Week(self.bars[cross].day, up, self.bars[start].day, entry, level, self.bars[stop].day, ends_by, worst, hit)

    def single(self, cross: int, min_days: int) -> Week | None:
        stop = self.expiry_after(cross, min_days)
        return None if stop is None else self.week(cross, cross, stop, "expiry")

    def rolling(self, n: int) -> list[Week]:
        cross = self.crosses[n]
        back = self.crosses[n + 1] if n + 1 < len(self.crosses) else None
        weeks, start = [], cross
        while True:
            stop = self.expiry_after(start, 1)
            if back is not None and (stop is None or stop >= back):
                weeks.append(self.week(cross, start, back, "cross back" if stop is None or stop > back else "expiry"))
                return weeks
            if stop is None:
                if start < len(self.bars) - 1:
                    weeks.append(self.week(cross, start, len(self.bars) - 1, "so far"))
                return weeks
            weeks.append(self.week(cross, start, stop, "expiry"))
            start = stop


def table(weeks: list[Week], rolling: bool) -> None:
    head = "| Cross day | Dir |" + (" Week from |" if rolling else "") + " Entry close | Level | Ends | Worst move | Touched? |"
    print(head)
    print("|" + "---|" * (head.count("|") - 1))
    for w in weeks:
        ends = f"{w.end}" + ("" if w.ends_by == "expiry" else f" ({w.ends_by})")
        touched = f"**yes, {w.hit}**" if w.hit else "no"
        mid = f" {w.start} |" if rolling else ""
        print(f"| {w.cross} | {'up' if w.up else 'down'} |{mid} {w.entry:,.0f} | {w.level:,.0f} | {ends} | {w.worst:+.2f}% | {touched} |")


def tally(weeks: list[Week]) -> str:
    done = [w for w in weeks if w.ends_by != "so far"]
    safe = sum(w.hit is None for w in done)
    worst_up = min((w.worst for w in done if w.up), default=0.0)
    worst_down = max((w.worst for w in done if not w.up), default=0.0)
    return f"safe {safe} of {len(done)} ({safe / len(done):.0%}); worst move against: up {worst_up:+.2f}%, down {worst_down:+.2f}%" if done else "nothing finished"


def main() -> None:
    distance = float(sys.argv[1]) if len(sys.argv) > 1 else 2.5
    years = sys.argv[2:] or ["2026"]
    study = Study(load(), distance)
    in_years = lambda d: str(d.year) in years  # noqa: E731
    summary: dict[str, dict[str, str]] = {}
    sections = []
    for name, title in (("A", "until the next weekly expiry"), ("A6", "until the first weekly expiry 6+ days away"), ("B", "level reset at every expiry, until the EMAs cross back")):
        per_year: dict[str, list[Week]] = {y: [] for y in years}
        for n, i in enumerate(study.crosses):
            day = study.bars[i].day
            if not in_years(day):
                continue
            if name == "B":
                per_year[str(day.year)] += study.rolling(n)
            else:
                w = study.single(i, 1 if name == "A" else 6)
                if w:
                    per_year[str(day.year)].append(w)
        summary[name] = {y: tally(ws) for y, ws in per_year.items()}
        summary[name]["all"] = tally([w for ws in per_year.values() for w in ws])
        sections.append((name, title, per_year))
    print(f"# Did Nifty touch {distance}% against an EMA 9/21 cross? ({', '.join(years)}; data to {study.bars[-1].day})\n")
    print("## Summary\n\n| Version | " + " | ".join(years) + " | All |\n|---|" + "---|" * (len(years) + 1))
    for name, title, _ in sections:
        print(f"| {name}: {title} | " + " | ".join(summary[name][y] for y in years) + f" | {summary[name]['all']} |")
    print()
    for name, title, per_year in sections:
        for y in years:
            print(f"## {name} {y}: {title}\n")
            table(per_year[y], name == "B")
            print(f"\n**{summary[name][y]}**\n")


if __name__ == "__main__":
    main()
