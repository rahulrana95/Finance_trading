"""Nifty 30-minute MACD: when the histogram turns green (or red), does Nifty stay on that side
until the histogram peaks? (T4.41)

Run from the repo root (needs pyarrow for the 1-minute file):
    uv run --with pyarrow --with pandas python strategies/intraday_macd30/study.py

Owner's test: at the close of the 30-minute bar where the MACD(12,26,9) histogram turns green
after red, sell an ATM put (bet: Nifty stays or rises). Hold until the histogram peaks: the
close of the first bar where the green bar is smaller than the one before. WIN if Nifty is then
no more than 20 points below the entry; LOSS if more than 20 below. Red flips are mirrored
(sell an ATM call, loss if more than 20 points above). Also tested: hold until the histogram
changes colour, and the MACD line crossing zero (hold until the MACD line turns).

Baseline: the same win rule for EVERY 30-minute bar held for the same number of bars, so we can
see whether the signal beats random timing.

Data: 1-minute Nifty spot (data/intraday/NIFTY_spot.parquet, 2021-05 to 2026-07-02) made into
30-minute bars starting 09:15 like TradingView; Yahoo 30-minute bars for the last 60 days
(2026-10-01 onward). July-September 2026 is missing. MACD is computed per data source.

This measures the index move only, not option profit: an ATM option loses or gains about half
the index move, plus time decay, minus costs. Research only: ATM selling is above the 0.12
delta limit in AGENTS.md and intraday trading is not in the rules.
"""

from __future__ import annotations

import datetime as dt
import json
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BAND = 20.0
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))


def from_minutes() -> pd.DataFrame:
    m = pd.read_parquet(ROOT / "data" / "intraday" / "NIFTY_spot.parquet")
    m = m.set_index("timestamp").sort_index()
    m = m.between_time("09:15", "15:29")
    bars = m.resample("30min", offset="15min").agg({"open": "first", "high": "max", "low": "min", "close": "last"})
    return bars.dropna()


def from_yahoo() -> pd.DataFrame:
    cache = HERE / "data" / "yahoo_30m.csv"
    cache.parent.mkdir(exist_ok=True)
    url = "https://query2.finance.yahoo.com/v8/finance/chart/%5ENSEI?range=60d&interval=30m"
    j = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30))
    r = j["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    df = pd.DataFrame({k: q[k] for k in ("open", "high", "low", "close")},
                      index=pd.DatetimeIndex([dt.datetime.fromtimestamp(t, IST) for t in r["timestamp"]], name="timestamp"))
    df = df.dropna()
    df.to_csv(cache)
    return df


def macd(c: pd.Series) -> tuple[pd.Series, pd.Series]:
    line = c.ewm(span=12, adjust=False).mean() - c.ewm(span=26, adjust=False).mean()
    return line, line - line.ewm(span=9, adjust=False).mean()


def events(df: pd.DataFrame) -> pd.DataFrame:
    """Every signal with its outcome. Warm-up: skip the first 100 bars of each source."""
    c = df.close.values
    line, hist = (x.values for x in macd(df.close))
    rows = []
    n = len(c)
    for t in range(100, n - 1):
        for kind, start, side in (
            ("histogram turns green", hist[t] > 0 >= hist[t - 1], 1),
            ("histogram turns red", hist[t] < 0 <= hist[t - 1], -1),
            ("MACD line crosses above 0", line[t] > 0 >= line[t - 1], 1),
            ("MACD line crosses below 0", line[t] < 0 <= line[t - 1], -1),
        ):
            if not start:
                continue
            zero = kind.startswith("MACD")
            exits = {}
            # exit 1: the histogram (or MACD line) peaks = first bar it shrinks
            series = line if zero else hist
            k = t + 1
            while k < n and side * series[k] >= side * series[k - 1] and side * series[k] > 0:
                k += 1
            exits["until it peaks"] = min(k, n - 1)
            # exit 2: until the colour changes (histogram) / until the MACD line crosses back
            k = t + 1
            while k < n and side * series[k] > 0:
                k += 1
            exits["until colour changes" if not zero else "until it crosses back"] = min(k, n - 1)
            for exit_name, k in exits.items():
                move = side * (c[k] - c[t])                      # + = in the bet's favour
                worst = side * ((df.low.values[t + 1:k + 1].min() if side > 0 else df.high.values[t + 1:k + 1].max()) - c[t])
                rows.append({"time": df.index[t], "signal": kind, "exit": exit_name, "bars": k - t, "move": move,
                             "worst": worst, "win": move >= -BAND})
    return pd.DataFrame(rows)


def baseline(df: pd.DataFrame, bars: pd.Series, side: int) -> float:
    """Chance a random bar 'wins' with the same hold lengths."""
    c = df.close.values
    rates = []
    for h, cnt in bars.value_counts().items():
        mv = side * (c[h:] - c[:-h]) if h > 0 else np.zeros(1)
        rates.append(((mv >= -BAND).mean(), cnt))
    return sum(r * w for r, w in rates) / sum(w for _, w in rates)


def main() -> None:
    mins = from_minutes()
    yh = from_yahoo()
    parts = {"2026 (Jan–Jun + Oct–Dec)": [mins[mins.index >= "2025-12-01"], yh],  # Dec 2025 only as warm-up
             "2021–2025": [mins[mins.index < "2026-01-01"]]}
    out = ["# Nifty 30-minute MACD: does price stay on the signal's side until the peak?\n",
           f"WIN = at the exit Nifty is no more than {BAND:g} points against the bet (owner's rule). "
           "'Worst' = deepest move against the bet during the hold. Random = every bar, same hold lengths.\n"]
    for name, srcs in parts.items():
        ev = []
        bases = {}
        for s in srcs:
            e = events(s)
            if name.startswith("2026"):
                e = e[e.time >= pd.Timestamp("2026-01-01", tz=IST)]
            ev.append(e)
            bases[id(s)] = s
        ev = pd.concat(ev)
        rows = []
        for (sig, ex), g in ev.groupby(["signal", "exit"], sort=False):
            side = 1 if ("green" in sig or "above" in sig) else -1
            base = np.mean([baseline(s, g.bars, side) for s in srcs])
            rows.append([sig, ex, len(g), f"{g.bars.median():.0f}", f"{100 * g.win.mean():.0f}%", f"{100 * base:.0f}%",
                         f"{g.move.mean():+.0f}", f"{g.move.median():+.0f}", f"{100 * (g.worst < -BAND).mean():.0f}%",
                         f"{g.move.min():+.0f}"])
        t = pd.DataFrame(rows, columns=["signal", "hold", "signals", "median bars held", "WIN %", "random WIN %",
                                        "avg move pts", "median move", "went >20 against during hold", "worst exit pts"])
        out.append(f"\n## {name}\n")
        out.append("| " + " | ".join(t.columns) + " |\n|" + "---|" * len(t.columns))
        out += ["| " + " | ".join(map(str, r)) + " |" for r in t.itertuples(index=False)]
    out.append("\nIndex points only, not option profit or costs. Research only; not a guarantee.")
    text = "\n".join(out) + "\n"
    (HERE / "results.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
