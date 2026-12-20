"""MACD green flips in one year, replayed on real NSE option prices.

Run from the repo root (v1 engine for fills and charges):
    uv run --project backend python strategies/nifty50_macd_flip_spread_green_flip/research/option_year.py 2025 [BHAV_ROOT]

Entry at the flip day's close: bull put spread, short put 1% (and 2%) below, hedge 200
points lower, nearest weekly expiry, held to expiry. Option prices come from the cache in
nifty50_9_21_ema_cross_spread_cross_pilot/data/nse_options/ (built from BHAV_ROOT the first time).
Rupees are per 65 units (today's lot) so years with other lot sizes compare fairly.
Writes ../results/option_prices_<year>.md.
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "strategies" / "portfolio_2026"))
sys.path.insert(0, str(HERE))

import replay  # noqa: E402  (also puts the EMA research folder on sys.path)
import option_sell  # noqa: E402
from ema_cross import load  # noqa: E402
from macd_flip import trades_for  # noqa: E402

UNITS = 65


def main(year: int, root: Path | None) -> None:
    opts = {}
    for y in (year, year + 1):
        option_sell.YEAR = str(y)
        try:
            opts.update(option_sell.load_options(root))
        except FileNotFoundError:
            pass  # next year not downloaded yet: only late-December expiries need it
    bars = load()
    idx = {b.day: i for i, b in enumerate(bars)}
    c = [b.c for b in bars]
    spot = replay.load_spot()
    info = {t.day: t for t in trades_for(year)[0] if t.kind == "close" and t.bull}
    sigs = [("MACD", d, True) for d in sorted(info)]
    out = [f"# MACD green flips, {year}, real NSE option prices\n",
           "Entry at the flip day's close, bull put spread, 200-point hedge, nearest weekly expiry, held to expiry. "
           f"Engine fills and all charges. Rupees per {UNITS} units.\n"]
    for dist in ("1", "2"):
        rows = replay.run(sigs, spot, opts, dist, 1, "hold")
        out += [f"## Short put {dist}% below\n",
                "| Enter | Exit (expiry) | Days | Nifty at entry | Sell / Buy put | Collected (points) | Nifty at expiry | "
                "Result | Worst against | Best in favour | P&L | Max loss | vs 50-day average | Last 20 days |",
                "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        tot = above = 0.0
        n_above = won = 0
        for r in rows:
            t = info[r.day]
            i = idx[r.day]
            sma = sum(c[i - 49:i + 1]) / 50
            r20 = (c[i] / c[i - 20] - 1) * 100
            lot = float(r.max_loss) / float(200 - r.credit)
            pnl = float(r.net) * UNITS / lot
            tot += pnl
            won += pnl > 0
            if t.entry >= sma:
                above += pnl
                n_above += 1
            out.append(f"| {r.day:%d %b} | {r.expiry:%d %b} | {(r.expiry - r.day).days} | {t.entry:,.0f} | "
                       f"{r.short:.0f} / {r.short - 200:.0f} | {r.credit:.2f} | {t.end:,.0f} | {t.result:+.2f}% | "
                       f"{t.worst:.2f}% | {t.best:.2f}% | {pnl:,.0f} | {float(r.max_loss) * UNITS / lot:,.0f} | "
                       f"{'above' if t.entry >= sma else 'BELOW'} | {r20:+.1f}% |")
        missing = sorted(set(info) - {r.day for r in rows})
        out.append(f"\n**{len(rows)} trades, {won} won, total ₹{tot:,.0f}. Only above the 50-day average: "
                   f"{n_above} trades, ₹{above:,.0f}.**" + (f" Not priced: {missing}." if missing else "") + "\n")
    (HERE.parent / "results" / f"option_prices_{year}.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main(int(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else None)
