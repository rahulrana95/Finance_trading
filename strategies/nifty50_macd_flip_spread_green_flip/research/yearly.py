"""Close-entry MACD histogram flips, each year 2016 to 2026, held to the next expiry.

Same rules as macd_flip.py's close entry: enter at the close of the day the histogram
bar really closes in the new colour, hold to the next weekly expiry close. Adds a
"never touched" check: was a level X% against the entry ever reached before expiry?

Nifty weekly options began in Feb 2019; for 2016 to 2018 the Thursday expiry is a
stand-in. Price only, no option prices or costs.

Run:  python3 yearly.py            (writes ../results/results_close_2016_2026.md)
"""

from __future__ import annotations

import statistics as st
from pathlib import Path

from macd_flip import Trade, trades_for

HERE = Path(__file__).resolve().parent
YEARS = range(2016, 2027)
LEVELS = (1.0, 1.5, 2.0, 2.5)
SIDES = ((True, "🟢 Red → green"), (False, "🔴 Green → red"))


def row(label: str, ts: list[Trade]) -> str:
    if not ts:
        return f"| {label} | 0 |" + " |" * (6 + len(LEVELS))
    won = sum(t.won for t in ts)
    safe = " | ".join(f"{sum(t.worst < x for t in ts)} of {len(ts)}" for x in LEVELS)
    return (f"| {label} | {len(ts)} | {won} ({won / len(ts):.0%}) | {st.mean(t.result for t in ts):+.2f}% | "
            f"{st.mean(t.worst for t in ts):.2f}% | {max(t.worst for t in ts):.2f}% | "
            f"{st.mean(t.best for t in ts):.2f}% | {max(t.best for t in ts):.2f}% | {safe} |")


HEAD = ("| Year | Trades | Finished on our side | Average result | Average worst against | Worst against | "
        "Average best in favour | Best in favour | " + " | ".join(f"Safe at {x:g}%" for x in LEVELS) + " |")
SEP = "|---" * (8 + len(LEVELS)) + "|"


def main() -> None:
    by_year: dict[int, list[Trade]] = {}
    last = None
    for y in YEARS:
        ts, last = trades_for(y)
        by_year[y] = [t for t in ts if t.kind == "close"]
    every = [t for y in YEARS for t in by_year[y]]
    o = ["# Nifty 50 MACD histogram flip, close entry, 2016 to 2026\n",
         f"Price only, data to {last}. MACD 12, 26, 9 on daily closes. Enter at the close of the day the "
         "histogram bar closes green after red (🟢, we want price up) or red after green (🔴, we want price down). "
         "Hold to the next weekly expiry close.\n",
         "- **Finished on our side**: expiry close above the entry (🟢) or below it (🔴).",
         "- **Worst against / best in favour**: from the entry close to the expiry close, using daily highs and lows.",
         "- **Safe at X%**: price never reached a level X% against the entry before expiry.",
         "- Expiry: Thursday until Aug 2025, Tuesday from Sep 2025, moved earlier for holidays. "
         "Weekly Nifty options began Feb 2019; 2016 to 2018 use Thursday as a stand-in.\n",
         "## All years together\n", HEAD.replace("Year", "Side"), SEP]
    for bull, side in SIDES:
        o.append(row(side, [t for t in every if t.bull == bull]))
    o.append(row("Both", every))
    for bull, side in SIDES:
        o += [f"\n## {side}, each year\n", HEAD, SEP]
        for y in YEARS:
            o.append(row(str(y), [t for t in by_year[y] if t.bull == bull]))
    o += ["\n## Biggest moves against\n", "| Day | Side | Entry | Expiry | Expiry close | Result | Worst against |",
          "|---|---|---|---|---|---|---|"]
    for t in sorted(every, key=lambda t: -t.worst)[:12]:
        o.append(trade_cells(t, short=True))
    for y in YEARS:
        o += [f"\n## {y}, every trade\n",
              "| Day | Side | Entry | Expiry | Expiry close | Result | Worst against | Best in favour |",
              "|---|---|---|---|---|---|---|---|"]
        o += [trade_cells(t) for t in by_year[y]]
    (HERE.parent / "results" / "results_close_2016_2026.md").write_text("\n".join(o) + "\n")
    print("\n".join(o[:40]))


def trade_cells(t: Trade, short: bool = False) -> str:
    side = "🟢" if t.bull else "🔴"
    mark = "✅" if t.won else "❌"
    cells = (f"| {t.day:%d %b %Y} | {side} | {t.entry:,.0f} | {t.expiry:%d %b} | {t.end:,.0f} | "
             f"{mark} {t.result:+.2f}% | {t.worst:.2f}% |")
    return cells if short else cells + f" {t.best:.2f}% |"


if __name__ == "__main__":
    main()
