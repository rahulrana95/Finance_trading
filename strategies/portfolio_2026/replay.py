"""2026 replay with real NSE option prices: both strategies, several strike distances and exits.

Run from the repo root (uses the v1 engine for fills and charges):
    uv run --project backend python strategies/portfolio_2026/replay.py BHAV_ROOT

Signals (known at that day's close, entered at that day's NSE closing prices):
  EMA   Nifty 50 9-21 EMA Cross Spread: up cross -> bull put spread, down cross -> bear call spread.
  MACD  Nifty 50 MACD Flip Spread: histogram closes green after red -> bull put spread.

Spread: short strike at least D% from spot (D = 1, 1.5, 2, 2.5, 3), hedge 200 points further, 1 lot.
Expiry: "near" = nearest expiry after the signal day; "6d+" = first expiry 6+ days away
(AGENTS.md section 1).
Exits:
  hold   hold to expiry, settle at intrinsic on Nifty's close.
  rules  every trading day at the close: stop when the spread costs 3x the credit, take
         profit when it costs 35% of the credit or less, and always close on the trading day
         before expiry (AGENTS.md: never hold into expiry day). Daily closes only, so a gap
         or an intraday spike past the stop is filled at the next close, as in real life
         for an end-of-day check.
Fills: the engine's model (worse of settle and close, minus a 2.5% half-spread and 1 tick).
Charges: brokerage, STT, exchange, SEBI, GST, stamp duty. Rupees per lot.
"""

from __future__ import annotations

import datetime as dt
import statistics as st
import sys
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "strategies" / "nifty50_9_21_ema_cross_spread_cross_pilot" / "research"))
sys.path.insert(0, str(ROOT / "strategies" / "nifty50_macd_flip_spread_green_flip" / "research"))

from fintrade.backtest.trades import close_trade, leg_bar  # noqa: E402
from option_sell import FILLS, build, ema, load_options, load_spot, settle, usable  # noqa: E402

import option_sell  # noqa: E402

STOP_X = Decimal(3)
TAKE_AT = Decimal("0.35")
HERE = Path(__file__).resolve().parent


@dataclass
class Row:
    strategy: str
    day: dt.date
    up: bool
    short: Decimal
    expiry: dt.date
    exit_day: dt.date
    how: str
    credit: Decimal
    max_loss: Decimal
    net: Decimal


def signals(spot: dict[dt.date, float]) -> list[tuple[str, dt.date, bool]]:
    days = sorted(spot)
    c = [spot[d] for d in days]
    e9, e21 = ema(c, 9), ema(c, 21)
    out = []
    for i in range(1, len(days)):
        if days[i].year == 2026 and e21[i - 1] is not None and (e9[i] > e21[i]) != (e9[i - 1] > e21[i - 1]):
            out.append(("EMA", days[i], e9[i] > e21[i]))
    e12, e26 = ema(c, 12), ema(c, 26)
    line = [None if e26[i] is None else e12[i] - e26[i] for i in range(len(c))]
    k = next(i for i, v in enumerate(line) if v is not None)
    sig = [None] * k + ema(line[k:], 9)
    hist = [None if sig[i] is None else line[i] - sig[i] for i in range(len(c))]
    for i in range(1, len(days)):
        if days[i].year == 2026 and hist[i - 1] is not None and hist[i - 1] < 0 < hist[i]:
            out.append(("MACD", days[i], True))
    return sorted(out, key=lambda s: (s[1], s[0]))


def run(sigs, spot, opts, dist: str, min_days: int, exits: str) -> list[Row]:
    option_sell.DISTANCE_PCT = Decimal(dist)
    trading = sorted(opts)
    rows = []
    for name, day, up in sigs:
        if day not in opts:
            continue
        built = build(day, opts[day], spot[day], up, min_days)
        if not built:
            continue
        trade, width = built
        exp = trade.position.expiry
        if exp > trading[-1] or exp not in spot:
            continue
        legs = trade.position.legs
        credit = trade.entry_prices[legs[0].contract] - trade.entry_prices[legs[1].contract]
        exit_day, how, net = exp, "expiry", None
        if exits == "rules":
            later = [d for d in trading if day < d < exp]
            for n, d in enumerate(later):
                bars = opts[d]
                try:
                    cost = leg_bar(bars, legs[0]).mark - leg_bar(bars, legs[1]).mark
                except KeyError:
                    continue
                if not all(usable(bars.get(leg.contract)) for leg in legs) and n < len(later) - 1:
                    continue
                last = n == len(later) - 1
                if cost >= STOP_X * credit or cost <= TAKE_AT * credit or last:
                    how = "stop" if cost >= STOP_X * credit else ("target" if cost <= TAKE_AT * credit else "day before expiry")
                    try:
                        net = close_trade(trade, d, bars, FILLS, [how]).net_pnl
                    except KeyError:
                        continue
                    exit_day = d
                    break
        if net is None:
            exit_day, how, net = exp, "expiry", settle(trade, spot[exp])
        rows.append(Row(name, day, up, legs[0].contract.strike, exp, exit_day, how, credit,
                        (width - credit) * trade.lot_size, net))
    return rows


def stats(rows: list[Row]) -> dict:
    nets = [r.net for r in rows]
    run_, peak, dd = Decimal(0), Decimal(0), Decimal(0)
    for r in sorted(rows, key=lambda r: r.exit_day):
        run_ += r.net
        peak = max(peak, run_)
        dd = min(dd, run_ - peak)
    wins = [x for x in nets if x > 0]
    losses = [x for x in nets if x <= 0]
    return {
        "n": len(rows), "won": len(wins), "total": sum(nets),
        "avg_win": sum(wins) / len(wins) if wins else Decimal(0),
        "avg_loss": sum(losses) / len(losses) if losses else Decimal(0),
        "worst": min(nets) if nets else Decimal(0), "dd": dd,
        "risk": Decimal(st.mean(float(r.max_loss) for r in rows)) if rows else Decimal(0),
        "stops": sum(r.how == "stop" for r in rows),
    }


def main(root: Path) -> None:
    spot = load_spot()
    opts = load_options(root)
    sigs = signals(spot)
    out = [f"# Both strategies, 2026, real NSE option prices (to {max(opts)})\n",
           "Rupees **per lot** (65 units), all charges in. Spread 200 points wide. "
           f"Rules exit = stop at {STOP_X}× credit, take profit at {int((1 - TAKE_AT) * 100)}% of credit, "
           "close the trading day before expiry. Checked at each day's close.\n",
           "| Strategy | Distance | Expiry | Exit | Trades | Won | Total ₹/lot | Avg win | Avg loss | Worst trade | Deepest drop | Avg max loss at entry | Stops |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    detail = {}
    for strat in ("EMA", "MACD", "Both"):
        chosen = [s for s in sigs if strat == "Both" or s[0] == strat]
        for dist in ("1", "1.5", "2", "2.5", "3"):
            for min_days, exp_name in ((1, "near"), (6, "6d+")):
                for exits in ("hold", "rules"):
                    rows = run(chosen, spot, opts, dist, min_days, exits)
                    s = stats(rows)
                    detail[(strat, dist, exp_name, exits)] = rows
                    out.append(f"| {strat} | {dist}% | {exp_name} | {exits} | {s['n']} | {s['won']} ({s['won'] / max(s['n'], 1):.0%}) | "
                               f"{s['total']:,.0f} | {s['avg_win']:,.0f} | {s['avg_loss']:,.0f} | {s['worst']:,.0f} | {s['dd']:,.0f} | "
                               f"{s['risk']:,.0f} | {s['stops']} |")
    for key in (("Both", "1", "near", "hold"), ("Both", "2", "near", "hold"), ("Both", "2", "6d+", "rules")):
        out += [f"\n## Trades: {key[0]}, {key[1]}%, {key[2]}, {key[3]}\n",
                "| Signal | Day | Side | Short | Expiry | Exit day | How | Credit (pts) | Max loss ₹ | Net ₹ |",
                "|---|---|---|---|---|---|---|---|---|---|"]
        for r in detail[key]:
            kind = "PE" if r.up else "CE"
            out.append(f"| {r.strategy} | {r.day} | {'up' if r.up else 'down'} | {r.short:.0f} {kind} | {r.expiry} | {r.exit_day} | "
                       f"{r.how} | {r.credit:.2f} | {r.max_loss:,.0f} | {r.net:,.0f} |")
    (HERE / "results_2026.md").write_text("\n".join(out) + "\n")
    print("\n".join(out[:42]))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
