"""Nifty 50 daily MACD (12, 26, 9) histogram flip, entered the same morning, held to expiry.

Run:  python3 macd_flip.py [year]        writes ../results/results_<year>.md

Bullish flip: yesterday's histogram bar was red (below 0) and today's turns green.
Bearish flip: yesterday green, today red.

The histogram is (1 - 2/10) x (MACD today - signal yesterday), so from yesterday's
numbers there is one exact Nifty price at which today's bar turns green (or red).
  Morning entry ("enter when the first green bar starts"): enter when Nifty reaches that
     price during the day: at the open if it opens past it, else at that price. Every
     such day counts, also when the bar ends the day red again (a false start).
  Close entry: enter at the close only when the day really closes green (confirmed).

Held until the next weekly expiry's close (Thursday until 31 Aug 2025, Tuesday after;
holiday = the trading day before). Measured from the entry price:
  - expiry close on our side (above entry for bullish, below for bearish)
  - worst move against and best move in favour, using daily highs and lows
    (the entry day's own high and low are included for the morning entry: with daily bars
    we cannot tell if they came before or after the entry, so this is the cautious view)
No look-ahead: the trigger price only uses bars up to yesterday.
"""

from __future__ import annotations

import datetime as dt
import statistics as st
import sys
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "results"
sys.path.insert(0, str(HERE.parents[1] / "nifty50_9_21_ema_cross_spread_cross_pilot" / "research"))  # shared Nifty data + helpers

from ema_cross import ema, load  # noqa: E402
from touch_check import expiry_on_or_after  # noqa: E402

A12, A26, A9 = 2 / 13, 2 / 27, 2 / 10


@dataclass
class Trade:
    kind: str  # "morning" or "close"
    bull: bool
    day: dt.date
    entry: float
    how: str
    confirmed: bool  # the bar closed in the new colour
    expiry: dt.date
    end: float
    worst: float  # % against (positive number)
    best: float  # % in favour (positive number)

    @property
    def won(self) -> bool:
        return self.end > self.entry if self.bull else self.end < self.entry

    @property
    def result(self) -> float:
        return (self.end / self.entry - 1) * 100 * (1 if self.bull else -1)


def main() -> None:
    year = int(sys.argv[1]) if len(sys.argv) > 1 else 2026
    trades, last = trades_for(year)
    write(year, trades, last)


def trades_for(year: int) -> tuple[list[Trade], dt.date]:
    """Every morning and close entry for one calendar year, plus the last data day."""
    bars = load()
    c = [b.c for b in bars]
    e12, e26 = ema(c, 12), ema(c, 26)
    macd = [None if e26[i] is None else e12[i] - e26[i] for i in range(len(c))]
    k = next(i for i, v in enumerate(macd) if v is not None)
    sig = [None] * k + ema(macd[k:], 9)
    hist = [None if sig[i] is None else macd[i] - sig[i] for i in range(len(c))]
    trades: list[Trade] = []
    for i in range(1, len(bars)):
        if hist[i - 1] is None or bars[i].day.year != year:
            continue
        b = bars[i]
        bull = hist[i - 1] < 0
        trigger = (sig[i - 1] - (1 - A12) * e12[i - 1] + (1 - A26) * e26[i - 1]) / (A12 - A26)
        confirmed = (hist[i] > 0) if bull else (hist[i] < 0)
        reached = b.h >= trigger if bull else b.l <= trigger
        # Next expiry after today. A holiday can move an expiry back onto today
        # (or earlier); then the next week's expiry is the one we hold to.
        exp = expiry_on_or_after(b.day + dt.timedelta(days=1))
        stop = max(j for j in range(len(bars)) if bars[j].day <= exp)
        while stop <= i and exp <= bars[-1].day:
            exp = expiry_on_or_after(exp + dt.timedelta(days=1))
            stop = max(j for j in range(len(bars)) if bars[j].day <= exp)
        if exp > bars[-1].day:
            continue
        if reached:
            opened_past = b.o >= trigger if bull else b.o <= trigger
            entry = b.o if opened_past else trigger
            trades.append(make("morning", bull, bars, i, i, stop, entry, "open" if opened_past else "intraday", confirmed))
        if confirmed:
            trades.append(make("close", bull, bars, i, i + 1, stop, b.c, "close", True))
    return trades, bars[-1].day


def make(kind, bull, bars, i, first, stop, entry, how, confirmed) -> Trade:
    span = bars[first : stop + 1]
    lo, hi = min(x.l for x in span), max(x.h for x in span)
    worst = max(0.0, (1 - lo / entry) * 100 if bull else (hi / entry - 1) * 100)
    best = max(0.0, (hi / entry - 1) * 100 if bull else (1 - lo / entry) * 100)
    return Trade(kind, bull, bars[i].day, entry, how, confirmed, bars[stop].day, bars[stop].c, worst, best)


def summary(ts: list[Trade]) -> str:
    if not ts:
        return "| 0 | | | | | | |"
    won = sum(t.won for t in ts)
    return (f"| {len(ts)} | {won} ({won / len(ts):.0%}) | {st.mean(t.result for t in ts):+.2f}% | "
            f"{st.mean(t.worst for t in ts):.2f}% | {max(t.worst for t in ts):.2f}% | "
            f"{st.mean(t.best for t in ts):.2f}% | {max(t.best for t in ts):.2f}% |")


def write(year: int, trades: list[Trade], last: dt.date) -> None:
    o = [f"# Nifty 50 daily MACD histogram flip → hold to next expiry, {year}\n",
         f"Price only, data to {last}. MACD 12, 26, 9 on daily closes (matches Groww / TradingView). "
         "Bullish = first green bar after red; bearish = first red bar after green.\n",
         "- **Morning entry**: enter as soon as Nifty reaches the price that turns today's bar green (red); at the open if it opens past it. Includes false starts.",
         "- **Close entry**: enter at the close, only when the bar really closes green (red).",
         "- \"Finished on our side\": expiry close above the entry (bullish) or below it (bearish).",
         "- Worst against / best in favour: from the entry price to the expiry close, using daily highs and lows.\n",
         "## Summary\n",
         "| Entry | Side | Trades | Finished on our side | Average result at expiry | Average worst against | Worst against | Average best in favour | Best in favour |",
         "|---|---|---|---|---|---|---|---|---|"]
    for kind, label in (("morning", "Morning"), ("close", "Close (confirmed)")):
        for bull, side in ((True, "Bullish (red → green)"), (False, "Bearish (green → red)")):
            o.append(f"| {label} | {side} " + summary([t for t in trades if t.kind == kind and t.bull == bull]))
    falses = [t for t in trades if t.kind == "morning" and not t.confirmed]
    o.append(f"\nFalse starts (bar turned during the day but closed back): {len(falses)} of "
             f"{sum(t.kind == 'morning' for t in trades)} morning entries; on our side at expiry {sum(t.won for t in falses)} of {len(falses)}.\n")
    for kind, label in (("morning", "Morning entry, every trade"), ("close", "Close entry, every trade")):
        o += [f"## {label}\n", "| Day | Side | Entry | How | Bar closed in new colour? | Expiry | Expiry close | Result | Worst against | Best in favour |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for t in [t for t in trades if t.kind == kind]:
            o.append(f"| {t.day:%d %b} | {'🟢 bull' if t.bull else '🔴 bear'} | {t.entry:,.0f} | {t.how} | {'yes' if t.confirmed else '**no, false start**'} | "
                     f"{t.expiry:%d %b} | {t.end:,.0f} | {'✅' if t.won else '❌'} {t.result:+.2f}% | {t.worst:.2f}% | {t.best:.2f}% |")
        o.append("")
    (OUT / f"results_{year}.md").write_text("\n".join(o))
    print("\n".join(o[:18]))


if __name__ == "__main__":
    main()
