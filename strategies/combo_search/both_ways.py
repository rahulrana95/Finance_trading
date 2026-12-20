"""Trade crosses in both directions: up cross -> bull put spread, down cross -> bear call spread.

    uv run --project backend python strategies/combo_search/both_ways.py

Uses the trades that search.py already priced on real NSE option prices (trades.csv.gz,
2019-2026), so nothing is re-priced. One position at a time (no new entry before the open
one expires), nearest expiry, 200 points wide, held to expiry, no extra hedge, 7,500 units on
Rs 50 L. The "trend" filter is the 20-day check in each direction: puts only when Nifty is
above its close 20 days earlier, calls only when it is below. Writes both_ways.md.
"""

from __future__ import annotations

import datetime as dt
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import search as S  # noqa: E402

FAMILIES = {
    "EMA both ways": {"P": {"EMA_UP"}, "C": {"EMA_DN"}},
    "MACD both ways": {"P": {"MACD_UP"}, "C": {"MACD_DN"}},
    "EMA + MACD both ways": {"P": {"TREND_UP"}, "C": {"EMA_DN", "MACD_DN"}},
    "Up only (Trend Rider family)": {"P": {"TREND_UP"}, "C": set()},
    "Down only (calls)": {"P": set(), "C": {"EMA_DN", "MACD_DN"}},
}
DISTS = ["0", "0.5", "1", "1.5", "2"]
FILTERS = ["none", "ret20"]


def run(rows, fam, dist, flt):
    picked = {}
    for r in rows:
        if r["dist"] != dist or r["width"] != "200" or r["expiry"] != "near" or r["exit"] != "hold" or r["hedge"] != "none":
            continue
        if r["signal"] not in fam[r["side"]]:
            continue
        if flt == "ret20" and r["filter_ret20"] != "True":
            continue
        picked.setdefault((r["day"], r["side"]), r)  # one row per day and side
    trades, busy = [], dt.date.min
    for (day, side), r in sorted(picked.items()):
        if day < busy:
            continue
        busy = dt.date.fromisoformat(r["exit_day"])
        trades.append((r["year"], side, day, r["spread_net"] * S.SIZE_UNITS / r["lot"]))
    return trades


def main() -> None:
    rows = S.load_trades()
    out = ["# Crosses traded both ways (real NSE prices, 2019–2026)", "",
           "Up cross → bull put spread; down cross → bear call spread. Nearest expiry, 200 wide, hold to expiry,",
           "one position at a time, 7,500 units on ₹50 L. Trend = Nifty above (puts) / below (calls) its close",
           "20 trading days earlier. Puts / calls = rupees from each side over all years.", "",
           "| Signals | Strike away | Trend filter | " + " | ".join(map(str, S.YEARS)) +
           " | Average | Losing years | Trades (won) | Puts ₹ L | Calls ₹ L | Worst trade |",
           "|" + "---|" * (len(S.YEARS) + 9)]
    best = []
    for name, fam in FAMILIES.items():
        for flt in FILTERS:
            for dist in DISTS:
                t = run(rows, fam, dist, flt)
                if not t:
                    continue
                yr = defaultdict(float)
                for y, _, _, v in t:
                    yr[y] += v
                rois = [yr[y] / S.CAPITAL * 100 for y in S.YEARS]
                avg = sum(rois) / len(rois)
                puts = sum(v for _, s, _, v in t if s == "P") / 1e5
                calls = sum(v for _, s, _, v in t if s == "C") / 1e5
                worst = min(v for *_, v in t) / 1e5
                out.append(f"| {name} | {dist}% | {'20-day' if flt == 'ret20' else 'none'} | "
                           + " | ".join(f"{r:+.1f}%" for r in rois)
                           + f" | **{avg:+.1f}%** | {sum(r < 0 for r in rois)} | {len(t)} ({sum(v > 0 for *_, v in t)}) | "
                           f"{puts:+.1f} | {calls:+.1f} | {worst:+.1f} L |")
                best.append((avg, name, dist, flt))
    out += ["", "Best by average (hindsight, not walk-forward):", ""]
    out += [f"{i + 1}. {n}, {d}% away, filter {f}: {a:+.1f}% a year" for i, (a, n, d, f) in enumerate(sorted(best, reverse=True)[:5])]
    Path(__file__).with_name("both_ways.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
