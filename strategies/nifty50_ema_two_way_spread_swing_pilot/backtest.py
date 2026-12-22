"""Check the algo: run signal.py's own decide() day by day on real NSE option prices.

    uv run --project backend python strategies/nifty50_ema_two_way_spread_swing_pilot/backtest.py [--trades]

Same method as Trend Rider's backtest.py: on ENTER, price the spread from that day's NSE
bhavcopy (committed cache in Cross Pilot's data/nse_options), sell the traded strike nearest
1% away, buy 200 points further, nearest expiry, fills at the worse of settle/close less a
2.5% half-spread and a tick, all charges, held to expiry and settled at intrinsic. One
position at a time. 7,500 units on Rs 50 L, compared with strategies/combo_search/both_ways.md.
"""

from __future__ import annotations

import argparse
import importlib.util
import sys
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "nifty50_9_21_ema_cross_spread_cross_pilot" / "research"))

import option_sell as O  # noqa: E402

_spec = importlib.util.spec_from_file_location("swing_pilot_signal", HERE / "signal.py")
algo = importlib.util.module_from_spec(_spec)
sys.modules["swing_pilot_signal"] = algo
_spec.loader.exec_module(algo)

SIZE = 7_500
CAPITAL = 5_000_000
YEARS = range(2019, 2027)
# strategies/combo_search/both_ways.md, EMA, 1% away, 200 wide, nearest expiry, hold, 20-day trend
EXPECTED = {
    True: {2019: 10.9, 2020: 2.7, 2021: 2.8, 2022: 10.0, 2023: 3.6, 2024: 13.1, 2025: 24.2, 2026: 26.7},
    False: {2019: 9.6, 2020: 15.2, 2021: 15.3, 2022: 2.3, 2023: 0.0, 2024: 15.1, 2025: 10.6, 2026: 14.3},
}


def run(calls: bool, name: str, show_trades: bool) -> list[dict]:
    O.DISTANCE_PCT = Decimal(str(algo.PLAN_PCT))
    O.HEDGE_POINTS = Decimal(algo.WIDTH)
    bars = algo.ema_sig.load()
    spot = {b.day: b.c for b in bars}
    busy, rows = None, []
    for year in YEARS:
        opts = {}
        for y in (year, year + 1):
            O.YEAR = str(y)
            try:
                opts.update(O.load_options())
            except FileNotFoundError:
                pass
        trading = sorted(opts)
        for day in [d for d in trading if d.year == year and d in spot]:
            d = algo.decide(day, now=day, busy_until=busy, bars=bars, calls=calls)
            if not d["action"].startswith("ENTER"):
                continue
            built = O.build(day, opts[day], spot[day], d["side"] == "PUT", 1)
            if not built:
                continue
            trade, _ = built
            exp = trade.position.expiry
            if exp > trading[-1] or exp not in spot:
                continue  # still open
            legs = trade.position.legs
            credit = float(trade.entry_prices[legs[0].contract] - trade.entry_prices[legs[1].contract])
            rupees = float(O.settle(trade, spot[exp])) * SIZE / trade.lot_size
            rows.append({"day": day, "year": year, "side": d["side"], "close": spot[day], "short": int(legs[0].contract.strike),
                         "hedge": int(legs[1].contract.strike), "expiry": exp, "spot_exp": spot[exp], "credit": credit, "rupees": rupees})
            busy = exp
        del opts

    print(f"\n{name}: backtest on real NSE option prices, 7,500 units on Rs 50 L")
    if show_trades:
        print(f"\n{'Entry':<12}{'Side':<6}{'Close':>8}{'Sell':>7}{'Buy':>7}  {'Expiry':<12}{'Nifty at exp':>13}{'Credit':>8}{'Rs':>13}")
        for r in rows:
            print(f"{r['day']!s:<12}{r['side']:<6}{r['close']:>8,.0f}{r['short']:>7}{r['hedge']:>7}  {r['expiry']!s:<12}"
                  f"{r['spot_exp']:>13,.0f}{r['credit']:>8.1f}{r['rupees']:>13,.0f}")
    print("\nYear   Trades  Won  ROI on Rs 50 L  Tested    Check   Worst trade")
    ok = True
    for y in YEARS:
        ys = [r for r in rows if r["year"] == y]
        roi = sum(r["rupees"] for r in ys) / CAPITAL * 100
        exp = EXPECTED[calls][y]
        same = abs(roi - exp) < 0.05
        ok &= same
        print(f"{y}   {len(ys):>6}  {sum(r['rupees'] > 0 for r in ys):>3}  {roi:>+13.1f}%  {exp:>+6.1f}%   {'MATCH' if same else 'DIFF':<6}  "
              f"{min((r['rupees'] for r in ys), default=0):>12,.0f}")
    worst = min(rows, key=lambda r: r["rupees"])
    for side in ("PUT", "CALL"):
        s = [r for r in rows if r["side"] == side]
        if s:
            print(f"{side:<5} side: {len(s)} trades, {sum(r['rupees'] > 0 for r in s)} won, Rs {sum(r['rupees'] for r in s):,.0f}")
    print(f"All: {len(rows)} trades, {sum(r['rupees'] > 0 for r in rows)} won, average "
          f"{sum(r['rupees'] for r in rows) / CAPITAL * 100 / len(YEARS):+.1f}% a year. Worst trade {worst['day']}: Rs {worst['rupees']:,.0f}.")
    print("RESULT: the daily algo reproduces the tested results." if ok else "RESULT: some years differ from the test (see DIFF).")
    print("Past results on hindsight-chosen settings; not a guarantee.\n")
    return rows


def main(calls: bool = True, name: str = algo.NAME) -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--trades", action="store_true", help="print every trade")
    run(calls, name, p.parse_args().trades)


if __name__ == "__main__":
    main()
