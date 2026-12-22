"""Write results.json for each algo that has a reproducing backtest, for the Algos app (v3).

    uv run --project backend python strategies/export_results.py

Runs each algo's own backtest.py (real NSE option prices, all charges, 7,500 units on
Rs 50 L) and saves the yearly table and every trade next to the algo. Nothing here sends
orders. Re-run after a backtest or its data changes.
"""

from __future__ import annotations

import contextlib
import datetime as dt
import importlib.util
import io
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CAPITAL = 5_000_000
UNITS = 7_500


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _summary(rows: list[dict], years: list[int]) -> dict:
    out = []
    for y in years:
        ys = [r for r in rows if r["day"].year == y]
        out.append({"year": y, "trades": len(ys), "won": sum(r["rupees"] > 0 for r in ys),
                    "roiPct": round(sum(r["rupees"] for r in ys) / CAPITAL * 100, 2),
                    "worstTrade": round(min((r["rupees"] for r in ys), default=0))})
    rois = [y["roiPct"] for y in out]
    worst = min(rows, key=lambda r: r["rupees"])
    return {"years": out, "avgRoiPct": round(sum(rois) / len(rois), 2), "losingYears": sum(v < 0 for v in rois),
            "trades": len(rows), "won": sum(r["rupees"] > 0 for r in rows),
            "worstTrade": {"day": worst["day"].isoformat(), "rupees": round(worst["rupees"])},
            "totalRupees": round(sum(r["rupees"] for r in rows))}


def _trades(rows: list[dict], default_side: str) -> list[dict]:
    return [{"entry": r["day"].isoformat(), "side": r.get("side", default_side), "signal": r.get("signal"),
             "close": round(r["close"], 2), "sell": r["short"], "buy": r["hedge"], "expiry": r["expiry"].isoformat(),
             "daysToExpiry": (r["expiry"] - r["day"]).days, "spotAtExpiry": round(r["spot_exp"], 2),
             "credit": round(r["credit"], 2), "rupees": round(r["rupees"])} for r in rows]


def write(folder: str, rows: list[dict], years: list[int], default_side: str, notes: list[str]) -> None:
    body = {"generated": dt.date.today().isoformat(), "units": UNITS, "capital": CAPITAL,
            "source": f"strategies/{folder}/backtest.py", "notes": notes,
            "summary": _summary(rows, years), "trades": _trades(rows, default_side)}
    (HERE / folder / "results.json").write_text(json.dumps(body, indent=1) + "\n")
    print(folder, body["summary"]["trades"], "trades", body["summary"]["avgRoiPct"], "% a year")


def main() -> None:
    quiet = contextlib.redirect_stdout(io.StringIO())
    tr = _load("trend_rider_backtest", HERE / "nifty50_trend_put_spread_trend_rider" / "backtest.py")
    with quiet:
        rows = tr.run(list(tr.EXPECTED), False)
    write("nifty50_trend_put_spread_trend_rider", rows, list(tr.EXPECTED), "PUT",
          ["Includes rule 5: trades with a credit under 10 points are skipped.",
           "Settings were chosen after seeing 2019-2026; the walk-forward test gave about +7.6% a year."])
    sp = _load("swing_pilot_backtest", HERE / "nifty50_ema_two_way_spread_swing_pilot" / "backtest.py")
    years = list(sp.YEARS)
    with contextlib.redirect_stdout(io.StringIO()):
        both = sp.run(True, "Swing Pilot", False)
    write("nifty50_ema_two_way_spread_swing_pilot", both, years, "PUT",
          ["Up cross with the trend up: bull put spread. Down cross with the trend not up: bear call spread."])
    with contextlib.redirect_stdout(io.StringIO()):
        puts = sp.run(False, "Up Pilot", False)
    write("nifty50_ema_up_spread_up_pilot", puts, years, "PUT", ["Swing Pilot with the call side off."])


if __name__ == "__main__":
    main()
