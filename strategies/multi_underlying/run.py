"""The Trend Rider (Trend Put Spread) rules on Bank Nifty and large-cap stocks, on real NSE option prices.

    uv run --project backend python strategies/multi_underlying/run.py CACHE_DIR [SYMBOL ...]
    uv run --project backend python strategies/multi_underlying/run.py CACHE_DIR --check

CACHE_DIR comes from extract.py. Same decide() as strategies/nifty50_trend_put_spread_trend_rider
(EMA 9/21 up cross or MACD green flip, close above the close 20 days ago, one position at a
time). Same trade, scaled to the underlying: sell the highest traded put at or below
close - 1%, buy the highest put at least 0.85% lower (200 points is 0.85% of Nifty at about
23,500), nearest expiry.

Prices: index closes from Yahoo (Nifty 50, Nifty Bank). Stock closes from NSE's own
underlying figure (files from 2024) or, before that, put-call parity on the day's option
closes (the old NSE files do not carry the spot; see --check). Signals use a series
adjusted for splits and bonuses. Index options are held to expiry and settled at
intrinsic. Stock options are physically settled, so they are closed at the last close
before expiry.

Size: every trade gets the same notional as 7,500 Nifty units on that day (Nifty's close
x 7,500), so returns on Rs 50 L compare across underlyings. NIFTY is run too, as a check
that this pipeline gives the same answer as backtest.py.
"""

from __future__ import annotations

import gzip
import csv
import datetime as dt
import math
import importlib.util
import sys
from collections import namedtuple
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "strategies" / "nifty50_9_21_ema_cross_spread_cross_pilot" / "research"))

import option_sell as O  # noqa: E402
from fintrade.core.bars import ContractKind, DailyContractBar, OptionType  # noqa: E402
from fintrade.core.instruments import OptionContract  # noqa: E402

_spec = importlib.util.spec_from_file_location("trend_put_signal", ROOT / "strategies" / "nifty50_trend_put_spread_trend_rider" / "signal.py")
algo = importlib.util.module_from_spec(_spec)
sys.modules["trend_put_signal"] = algo
_spec.loader.exec_module(algo)

YEARS = range(2019, 2027)
WIDTH_PCT = 0.85
CARRY = 0.065
CAPITAL = 5_000_000
NIFTY_UNITS = 7_500
INDICES = {"NIFTY", "BANKNIFTY"}
HERE = Path(__file__).resolve().parent
YAHOO_FILES = {  # exact index closes; stocks use NSE's figure or put-call parity
    "NIFTY": ROOT / "strategies" / "nifty50_9_21_ema_cross_spread_cross_pilot" / "data" / "nifty50_daily.csv",
    "BANKNIFTY": HERE / "data" / "banknifty_daily.csv",
}
Bar = namedtuple("Bar", "day c")


def read(path: Path):
    conv = {"trade_date": dt.date.fromisoformat, "expiry": dt.date.fromisoformat, "symbol": str, "kind": ContractKind,
            "option_type": OptionType, "contracts_traded": int, "open_interest": int, "change_in_oi": int, "lot_size": int}
    opts, futs = {}, {}
    with gzip.open(path, "rt", newline="") as f:
        for r in csv.DictReader(f):
            b = DailyContractBar(**{k: (None if r[k] == "" else conv.get(k, Decimal)(r[k])) for k in O.FIELDS})
            if b.kind is ContractKind.FUTURE:
                futs.setdefault(b.trade_date, []).append(b)
            else:
                opts.setdefault(b.trade_date, {})[OptionContract(b.symbol, b.expiry, b.strike, b.option_type)] = b
    return opts, futs


def load(cache: Path, sym: str):
    opts, futs = {}, {}
    for y in YEARS:
        p = cache / f"{sym}_{y}.csv.gz"
        if p.exists():
            o, f = read(p)
            opts.update(o)
            futs.update(f)
    yahoo = YAHOO_FILES.get(sym)
    if yahoo:
        with open(yahoo) as f:
            spot = {dt.date.fromisoformat(r["day"]): float(r["close"]) for r in csv.DictReader(f)}
        return opts, spot
    return opts, {d: v for d in opts if (v := parity_spot(d, opts[d])) is not None}


def parity_spot(day, bars) -> float | None:
    """The underlying's close: NSE's own figure when the file has it, else put-call parity.

    Parity at the strike where call and put are closest in price, nearest expiry:
    S = C - P + K x e^(-r t).
    """
    und = next((float(b.underlying) for b in bars.values() if b.underlying), None)
    if und:
        return und
    later = [c.expiry for c in bars if c.expiry > day]  # on expiry day old files put the spot in "settle"
    if not later:
        return None
    exp = min(later)
    calls = {c.strike: b for c, b in bars.items() if c.expiry == exp and c.option_type is OptionType.CALL and O.usable(b)}
    puts = {c.strike: b for c, b in bars.items() if c.expiry == exp and c.option_type is OptionType.PUT and O.usable(b)}
    both = [k for k in calls if k in puts]
    if not both:
        return None
    k = min(both, key=lambda k: abs(calls[k].mark - puts[k].mark))
    t = (exp - day).days / 365
    return float(calls[k].mark - puts[k].mark) + float(k) * math.exp(-CARRY * t)


def adjusted(spot: dict) -> list:
    """Closes with splits and bonuses removed (an overnight move of 30% or more is a corporate action)."""
    days = sorted(spot)
    c = [spot[d] for d in days]
    for i in range(1, len(c)):
        r = c[i] / c[i - 1]
        if r < 0.7 or r > 1.4:
            c[:i] = [v * r for v in c[:i]]
    return [Bar(d, v) for d, v in zip(days, c)]


def run(cache: Path, sym: str, nifty_spot: dict, fixed_points: float | None = None) -> list[dict]:
    opts, spot = load(cache, sym)
    series = adjusted(spot)
    days = [b.day for b in series]
    O.DISTANCE_PCT = Decimal(str(algo.PLAN_PCT))
    rows, busy = [], None
    for i, day in enumerate(days):
        if i < 60 or day not in opts:
            continue
        d = algo.decide(day, now=day, busy_until=busy, bars=series)
        if not d["action"].startswith("ENTER"):
            continue
        O.HEDGE_POINTS = Decimal(str(fixed_points or round(spot[day] * WIDTH_PCT / 100, 2)))
        built = O.build(day, opts[day], spot[day], True, 1)
        if not built:
            continue
        trade, _ = built
        exp = trade.position.expiry
        if exp > days[-1]:
            continue
        if sym in INDICES:
            if exp not in spot:
                continue
            exit_day, net, how = exp, O.settle(trade, spot[exp]), "expiry"
        else:
            # Physically settled: closed at the last close before expiry, valued at intrinsic
            # (one day of time value left is ignored). Thin far-strike closes can be hours stale,
            # so quoted prices there would overstate the loss.
            exit_day = max(x for x in days if x < exp)
            if exit_day not in spot:
                continue
            net, how = O.settle(trade, spot[exit_day]), "closed day before"
        legs = trade.position.legs
        credit = float(trade.entry_prices[legs[0].contract] - trade.entry_prices[legs[1].contract])
        width = float(legs[0].contract.strike - legs[1].contract.strike)
        if not 0 < credit < width:
            continue  # impossible prices (e.g. strikes adjusted after a demerger)
        units = NIFTY_UNITS * nifty_spot.get(day, spot[day]) / spot[day]  # same notional as 7,500 Nifty
        rupees = float(net) / trade.lot_size * units
        rows.append({"sym": sym, "day": day, "exit": exit_day, "how": how, "spot": spot[day], "short": float(legs[0].contract.strike),
                     "width": width, "credit": credit, "rupees": rupees, "full_loss": (width - credit) * units,
                     "lots_traded": legs[0] and opts[day][legs[0].contract].contracts_traded,
                     "units": units, "lot": trade.lot_size, "dte": (exp - day).days})
        busy = exp
    return rows


def check(cache: Path) -> None:
    """1) this pipeline on Nifty with 200-point spreads must equal backtest.py;
    2) put-call parity closes vs Yahoo closes for both indices (how good the stock closes are)."""
    _, nspot = load(cache, "NIFTY")
    rows = run(cache, "NIFTY", nspot, fixed_points=200)
    print("Nifty, 200 points, by year:", " ".join(f"{y} {sum(r['rupees'] for r in rows if r['day'].year == y) / CAPITAL * 100:+.1f}" for y in YEARS),
          f"({len(rows)} trades; backtest.py: 71 trades, +20.2 +43.0 +27.9 +6.4 +4.7 +33.4 +29.2 +16.7)")
    for sym in INDICES:
        opts, spot = load(cache, sym)
        d = sorted(abs(p / spot[k] - 1) * 100 for k in opts if k in spot and (p := parity_spot(k, {c: b for c, b in opts[k].items()})) and
                   not any(b.underlying for b in opts[k].values()))
        print(f"{sym} parity vs Yahoo close, {len(d)} days before 2024: median {d[len(d) // 2]:.3f}%, 95th pct {d[int(len(d) * .95)]:.3f}%, max {d[-1]:.2f}%")


def main() -> None:
    cache = Path(sys.argv[1])
    if sys.argv[2:] == ["--check"]:
        check(cache)
        return
    syms = sys.argv[2:] or ["NIFTY", "BANKNIFTY", "RELIANCE", "HDFCBANK", "ICICIBANK", "INFY", "TCS", "ITC", "HINDUNILVR", "BHARTIARTL"]
    _, nspot = load(cache, "NIFTY")
    allrows = []
    for s in syms:
        rows = run(cache, s, nspot)
        allrows += rows
        yr = {y: [r for r in rows if r["day"].year == y] for y in YEARS}
        rets = [sum(r["rupees"] for r in yr[y]) / CAPITAL * 100 for y in YEARS]
        worst = min(rows, key=lambda r: r["rupees"]) if rows else None
        print(f"{s:<11} " + " ".join(f"{v:+6.1f}" for v in rets) +
              f" | avg {sum(rets) / len(rets):+5.1f}% | {len(rows)} trades, {sum(r['rupees'] > 0 for r in rows)} won"
              + (f" | worst {worst['day']} Rs {worst['rupees']:,.0f}" if worst else ""), flush=True)
    out = Path(__file__).parent / "trades.csv"
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(allrows[0]))
        w.writeheader()
        w.writerows(allrows)


if __name__ == "__main__":
    main()
