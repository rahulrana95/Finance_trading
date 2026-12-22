"""Check the algo: run signal.py's own decide() day by day on real NSE option prices.

From the repo root:
    uv run --project backend python strategies/nifty50_trend_put_spread_trend_rider/backtest.py
    uv run --project backend python strategies/nifty50_trend_put_spread_trend_rider/backtest.py --years 2025 2026 --trades

For every trading day 2019-2026 it asks decide() (the same function the daily script uses,
fed only the closes up to that day). On ENTER it prices the spread from that day's NSE
bhavcopy (committed cache in nifty50_9_21_ema_cross_spread_cross_pilot/data/nse_options): sell the
highest traded put at or below close - 1%, buy the put 200 points lower, nearest expiry.
Fills are the worse of settle/close less a 2.5% half-spread and a tick, with all charges
(v1 engine). Held to expiry and settled at intrinsic value, with STT on exercise.
No new entry until that expiry (one position at a time). Rule 5: a trade whose credit is
under 10 points (signal.MIN_CREDIT) is skipped and leaves no position open.
--no-credit-rule turns rule 5 off and must reproduce the combo search exactly.

Money is shown for 7,500 units (about 115 lots of 65) on Rs 50 L, the owner's size, and
compared with the combo search (strategies/combo_search/results.md). Matching numbers
mean the daily script is the same algo that was tested.
"""

from __future__ import annotations

import argparse
import sys
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "nifty50_9_21_ema_cross_spread_cross_pilot" / "research"))

import importlib.util  # noqa: E402

import option_sell as O  # noqa: E402

_spec = importlib.util.spec_from_file_location("trend_put_signal", HERE / "signal.py")
algo = importlib.util.module_from_spec(_spec)
sys.modules["trend_put_signal"] = algo
_spec.loader.exec_module(algo)

UNITS_REF = 65
SIZE = 7_500
CAPITAL = 5_000_000
# combo_search results.md: TREND_UP, ret20, 1%, 200 wide, nearest expiry, hold, no hedge
EXPECTED_NO_RULE = {2019: 20.2, 2020: 43.0, 2021: 27.9, 2022: 6.4, 2023: 4.7, 2024: 33.4, 2025: 29.2, 2026: 16.7}


# With rule 5 (skip credit under 10 points): 54 trades, 52 won (2026-12-20)
EXPECTED = {2019: 18.5, 2020: 41.3, 2021: 27.3, 2022: 6.4, 2023: 3.4, 2024: 32.4, 2025: 28.0, 2026: 16.7}


def run(years: list[int], show_trades: bool, credit_rule: bool = True) -> list[dict]:
    expected = EXPECTED if credit_rule else EXPECTED_NO_RULE
    O.DISTANCE_PCT = Decimal(str(algo.PLAN_PCT))
    O.HEDGE_POINTS = Decimal(algo.WIDTH)
    bars = algo.ema_sig.load()
    spot = {b.day: b.c for b in bars}
    busy = None
    rows = []
    for year in years:
        opts = {}
        for y in (year, year + 1):
            O.YEAR = str(y)
            try:
                opts.update(O.load_options())
            except FileNotFoundError:
                pass
        trading = sorted(opts)
        for day in [d for d in trading if d.year == year and d in spot]:
            d = algo.decide(day, now=day, busy_until=busy, bars=bars)
            if not d["action"].startswith("ENTER"):
                continue
            built = O.build(day, opts[day], spot[day], True, 1)
            if not built:
                continue
            trade, width = built
            exp = trade.position.expiry
            if exp > trading[-1] or exp not in spot:
                continue  # expiry not in the data yet (still open)
            legs = trade.position.legs
            credit = trade.entry_prices[legs[0].contract] - trade.entry_prices[legs[1].contract]
            if credit_rule and float(credit) < algo.MIN_CREDIT:
                continue  # rule 5: skipped, no position, the next signal may enter
            net = O.settle(trade, spot[exp])
            per65 = float(net) * UNITS_REF / trade.lot_size
            rows.append({
                "day": day, "year": year, "close": spot[day], "short": int(legs[0].contract.strike),
                "hedge": int(legs[1].contract.strike), "expiry": exp, "spot_exp": spot[exp],
                "credit": float(credit), "per65": per65, "rupees": per65 * SIZE / UNITS_REF,
                "signal": "+".join(x for x, on in (("EMA", d["ema_up"]), ("MACD", d["macd_green"])) if on),
            })
            busy = exp
        del opts

    if show_trades:
        print(f"\n{'Entry':<12}{'Signal':<10}{'Close':>8}{'Sell':>7}{'Buy':>7}  {'Expiry':<12}{'Nifty at exp':>13}"
              f"{'Credit':>8}{'Rs @7,500 units':>17}")
        for r in rows:
            print(f"{r['day']!s:<12}{r['signal']:<10}{r['close']:>8,.0f}{r['short']:>7}{r['hedge']:>7}  {r['expiry']!s:<12}"
                  f"{r['spot_exp']:>13,.0f}{r['credit']:>8.1f}{r['rupees']:>17,.0f}")

    print(f"\nYear   Trades  Won  ROI on Rs 50 L      Expected  Check   Worst trade")
    ok = True
    for y in years:
        ys = [r for r in rows if r["year"] == y]
        roi = sum(r["rupees"] for r in ys) / CAPITAL * 100
        worst = min((r["rupees"] for r in ys), default=0)
        exp = expected.get(y)
        same = exp is not None and abs(roi - exp) < 0.05
        ok &= same or exp is None
        print(f"{y}   {len(ys):>6}  {sum(r['rupees'] > 0 for r in ys):>3}  {roi:>+13.1f}%  "
              f"{'' if exp is None else f'{exp:+.1f}%':>12}  {'MATCH' if same else 'DIFF':<6}  {worst:>12,.0f}")
    worst = min(rows, key=lambda r: r["rupees"])
    print(f"\nAll: {len(rows)} trades, {sum(r['rupees'] > 0 for r in rows)} won. "
          f"Worst trade {worst['day']}: Rs {worst['rupees']:,.0f} at 7,500 units.")
    print("RESULT: the daily algo reproduces the tested results" + ("." if credit_rule else " (combo search, no credit rule).") if ok else
          "RESULT: some years differ from the combo search (see DIFF).")
    print("Past results on hindsight-chosen settings; not a guarantee.\n")
    return rows


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--years", type=int, nargs="+", default=list(EXPECTED))
    p.add_argument("--trades", action="store_true", help="print every trade")
    p.add_argument("--no-credit-rule", action="store_true", help="trade every signal (the original combo search)")
    a = p.parse_args()
    run(a.years, a.trades, not a.no_credit_rule)


if __name__ == "__main__":
    main()
