"""Is Trend Rider's +21.8% a year a lucky peak or a plateau? (T4.40)

Re-runs backtest.run() (signal.py's own decide(), real NSE option prices, all costs, rule 5)
with nearby settings: sell 0.75 / 1 / 1.25 / 1.5% below, 150 / 200 / 250 points wide, trend
check 15 / 20 / 25 days. If nearby settings make about the same, the result is a plateau;
if they drop off, the chosen setting was a lucky peak.

From the repo root:
    uv run --project backend python strategies/nifty50_trend_put_spread_trend_rider/neighbours.py
"""

from __future__ import annotations

import contextlib
import io
import itertools
from pathlib import Path

import backtest as B

HERE = Path(__file__).resolve().parent
YEARS = list(range(2019, 2027))
_cache: dict = {}
_load = B.O.load_options


def cached_load(root=None):
    if B.O.YEAR not in _cache:
        _cache[B.O.YEAR] = _load(root)
    return _cache[B.O.YEAR]


def one(pct: float, width: int, trend: int) -> dict:
    B.algo.PLAN_PCT, B.algo.WIDTH, B.algo.TREND_DAYS = pct, width, trend
    with contextlib.redirect_stdout(io.StringIO()):
        rows = B.run(YEARS, False)
    by_year = {y: sum(r["rupees"] for r in rows if r["year"] == y) / B.CAPITAL * 100 for y in YEARS}
    risk = sum((width - r["credit"]) * B.SIZE for r in rows)
    return {
        "sell below": f"{pct:g}%", "width": width, "trend days": trend, "trades": len(rows),
        "lost": sum(r["rupees"] < 0 for r in rows), "avg %/yr": sum(by_year.values()) / len(YEARS),
        "worst year %": min(by_year.values()), "losing years": sum(v < 0 for v in by_year.values()),
        "worst trade ₹L": min((r["rupees"] for r in rows), default=0) / 1e5,
        "won per ₹ risked": sum(r["rupees"] for r in rows) / risk if risk else 0,
    }


def main() -> None:
    B.O.load_options = cached_load
    res = [one(p, w, t) for p, w, t in itertools.product((0.75, 1.0, 1.25, 1.5), (150, 200, 250), (15, 20, 25))]
    cols = list(res[0])
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in res:
        star = " **(chosen)**" if (r["sell below"], r["width"], r["trend days"]) == ("1%", 200, 20) else ""
        lines.append("| " + " | ".join(
            (f"{r[c]:+.1f}" if c in ("avg %/yr", "worst year %") else f"{r[c]:.2f}" if c == "worst trade ₹L"
             else f"{r[c]:.3f}" if c == "won per ₹ risked" else str(r[c])) for c in cols) + star + " |")
    avg = sorted(r["avg %/yr"] for r in res)
    text = ("# Trend Rider: nearby settings (2019–2026, 7,500 units on ₹50 L, rule 5 on)\n\n" + "\n".join(lines)
            + f"\n\nAcross all 36 settings: median {avg[len(avg) // 2]:+.1f}%/yr, lowest {avg[0]:+.1f}%, highest {avg[-1]:+.1f}%; "
            f"settings with at least one losing year: {sum(r['losing years'] > 0 for r in res)} of 36.\n"
            "Same years the settings were picked on: this shows the shape around the choice, not out-of-sample proof. "
            "Not a guarantee.\n")
    (HERE / "neighbours_output.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
