"""Option-selling replay of the EMA 9 / 21 cross on Nifty, with real NSE option prices.

Run from the repo root (uses the v1 engine for fills and charges):
    uv run --project backend python strategies/nifty50_9_21_ema_cross_spread_cross_pilot/research/option_sell.py BHAV_ROOT

BHAV_ROOT is a folder filled by `fintrade.services.bhavcopy_download` (NSE F&O daily files).

Signal: EMA 9 and EMA 21 of Nifty's daily close (nifty50_daily.csv). A cross is known at
that day's close, so every entry is priced at that day's NSE closing prices.

Position: always defined risk, 1 lot. Up cross -> bull put spread: sell the put at least
DISTANCE_PCT below spot, buy the put HEDGE_POINTS further down. Down cross -> bear call
spread, mirrored. Fills: the engine's model (worse of settle and close, minus a 2.5%
half-spread and 1 tick). Charges: brokerage, STT, exchange, SEBI, GST, stamp duty.

Versions:
  A  "next Tuesday": nearest expiry after the cross day, held to expiry.
  A6 the same, but the first expiry at least 6 days away (today's rule in AGENTS.md).
  B  "till next cross": enter as A; at each expiry while the EMAs have not crossed back,
     open a new spread in the next expiry at that day's close, DISTANCE_PCT from spot;
     on the cross back, close the open spread at that day's close.

Held to expiry, a spread settles at intrinsic value on Nifty's close that day (NSE uses a
closing average; the close is a close stand-in), with STT of 0.125% on any long leg that
finishes in the money.
"""

from __future__ import annotations

import csv
import datetime as dt
import gzip
import sys
from dataclasses import dataclass, fields
from decimal import Decimal
from pathlib import Path

from fintrade.adapters.nse.bhavcopy_parser import parse_bhavcopy
from fintrade.backtest.fills import BarFillModel, FillConfig, ProportionalSpread
from fintrade.backtest.trades import OpenTrade, Ticket, close_trade, open_trade
from fintrade.core.bars import ContractKind, DailyContractBar, OptionType
from fintrade.core.instruments import CreditSpread, Leg, OptionContract, Side

HERE = Path(__file__).parent
DATA = HERE.parent / "data"
DISTANCE_PCT = Decimal("2.5")
HEDGE_POINTS = Decimal(200)
EXERCISE_STT = Decimal("0.00125")
YEAR = "2026"
FILLS = BarFillModel(FillConfig(), ProportionalSpread())


def load_spot() -> dict[dt.date, float]:
    with open(DATA / "nifty50_daily.csv") as f:
        return {dt.date.fromisoformat(r["day"]): float(r["close"]) for r in csv.DictReader(f)}


def ema(values: list[float], n: int) -> list[float | None]:
    out: list[float | None] = [None] * len(values)
    k, prev = 2 / (n + 1), sum(values[:n]) / n
    out[n - 1] = prev
    for i in range(n, len(values)):
        prev = values[i] * k + prev * (1 - k)
        out[i] = prev
    return out


CACHE = DATA / "nse_options"
CACHE_BAND = 0.15  # keep strikes within 15% of Nifty's close
CACHE_DAYS = 45  # and expiries at most 45 days away
FIELDS = [f.name for f in fields(DailyContractBar)]


def load_options(root: Path | None = None) -> dict[dt.date, dict[OptionContract, DailyContractBar]]:
    """Nifty option bars for YEAR, keyed by day and contract.

    Reads the small cache in data/nse_options/ (committed) when it exists; otherwise parses
    the raw NSE files under root/YEAR (from fintrade.services.bhavcopy_download) and writes
    the cache, so each year is downloaded and parsed only once.
    """
    path = CACHE / f"nifty_options_{YEAR}.csv.gz"
    if path.exists():
        return _read_cache(path)
    if root is None:
        raise FileNotFoundError(f"no cache {path} and no bhavcopy folder given")
    spot = load_spot()
    out = {}
    for zp in sorted((root / YEAR).glob("*.csv.zip")):
        day = dt.date.fromisoformat(zp.name[:10])
        s = spot.get(day)
        keep = []
        for b in parse_bhavcopy(zp.read_bytes(), day):
            if b.kind is not ContractKind.OPTION or (b.expiry - day).days > CACHE_DAYS:
                continue
            if s is not None and abs(float(b.strike) / s - 1) > CACHE_BAND:
                continue
            keep.append(b)
        out[day] = {OptionContract(b.symbol, b.expiry, b.strike, b.option_type): b for b in keep}
    _write_cache(path, out)
    return out


def _write_cache(path: Path, days: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt", newline="") as f:
        w = csv.writer(f)
        w.writerow(FIELDS)
        for day in sorted(days):
            for b in days[day].values():
                w.writerow(["" if getattr(b, k) is None else getattr(b, k) for k in FIELDS])


def _read_cache(path: Path) -> dict[dt.date, dict[OptionContract, DailyContractBar]]:
    conv = {
        "trade_date": dt.date.fromisoformat, "expiry": dt.date.fromisoformat, "symbol": str,
        "kind": ContractKind, "option_type": OptionType, "contracts_traded": int, "open_interest": int,
        "change_in_oi": int, "lot_size": int,
    }
    out: dict = {}
    with gzip.open(path, "rt", newline="") as f:
        for r in csv.DictReader(f):
            vals = {k: (None if r[k] == "" else conv.get(k, Decimal)(r[k])) for k in FIELDS}
            b = DailyContractBar(**vals)
            out.setdefault(b.trade_date, {})[OptionContract(b.symbol, b.expiry, b.strike, b.option_type)] = b
    return out


@dataclass
class Result:
    version: str
    up: bool
    entry_day: dt.date
    spot: float
    short: Decimal
    hedge: Decimal
    expiry: dt.date
    exit_day: dt.date
    how: str
    credit_pts: Decimal
    net: Decimal
    max_loss: Decimal


def usable(bar: DailyContractBar | None) -> bool:
    return bar is not None and bar.contracts_traded > 0 and bar.mark > 0


def build(day, bars, spot: float, up: bool, min_days: int) -> tuple[OpenTrade, Decimal] | None:
    expiries = sorted({c.expiry for c in bars if (c.expiry - day).days >= min_days})
    if not expiries:
        return None
    expiry = expiries[0]
    kind = OptionType.PUT if up else OptionType.CALL
    strikes = sorted({c.strike for c, b in bars.items() if c.expiry == expiry and c.option_type is kind and usable(b)})
    target = Decimal(str(spot)) * (1 - DISTANCE_PCT / 100 if up else 1 + DISTANCE_PCT / 100)
    shorts = [k for k in strikes if (k <= target if up else k >= target)]
    if not shorts:
        return None
    short = max(shorts) if up else min(shorts)
    hedges = [k for k in strikes if (k <= short - HEDGE_POINTS if up else k >= short + HEDGE_POINTS)]
    if not hedges:
        return None
    hedge = max(hedges) if up else min(hedges)
    sym = next(iter(bars)).symbol
    leg = lambda k, side: Leg(OptionContract(sym, expiry, k, kind), side, 1)  # noqa: E731
    spread = CreditSpread(leg(short, Side.SELL), leg(hedge, Side.BUY))
    lot = next((b.lot_size for b in bars.values() if b.lot_size), None) or infer_lot(bars, expiry)
    return open_trade(Ticket(0, spread, lot, Decimal(0)), day, bars, FILLS), short - hedge if up else hedge - short


def infer_lot(bars, expiry) -> int:
    """Lot size for files that do not state it (NSE's format before July 2024).

    Open interest is in units and always a whole number of lots, so the greatest common
    divisor of that expiry's open interest and its daily change is the lot (or, rarely, a
    multiple of it). Results here are normalised per unit, so a multiple only shifts
    charges slightly.
    """
    from math import gcd

    g = 0
    for c, b in bars.items():
        if c.expiry == expiry:
            for v in (b.open_interest, b.change_in_oi):
                g = gcd(g, abs(v))
    return g if g >= 15 else 75


def settle(trade: OpenTrade, spot: float) -> Decimal:
    """Net P&L when held to expiry and settled at intrinsic value."""
    s = Decimal(str(spot))
    gross = Decimal(0)
    stt = Decimal(0)
    for leg in trade.position.legs:
        c = leg.contract
        intrinsic = max(Decimal(0), (c.strike - s) if c.option_type is OptionType.PUT else (s - c.strike))
        entry = trade.entry_prices[c]
        units = trade.lot_size * leg.lots
        if leg.side is Side.SELL:
            gross += (entry - intrinsic) * units
        else:
            gross += (intrinsic - entry) * units
            stt += intrinsic * units * EXERCISE_STT
    return gross - trade.entry_costs - stt


def record(version, up, trade, spot, width, exit_day, how, net) -> Result:
    short, hedge = (leg.contract.strike for leg in trade.position.legs)
    credit = trade.entry_prices[trade.position.legs[0].contract] - trade.entry_prices[trade.position.legs[1].contract]
    return Result(version, up, trade.entry_day, spot, short, hedge, trade.position.expiry, exit_day, how, credit, net, (width - credit) * trade.lot_size)


def main(root: Path) -> None:
    spot = load_spot()
    days = sorted(spot)
    closes = [spot[d] for d in days]
    e9, e21 = ema(closes, 9), ema(closes, 21)
    opts = load_options(root)
    state = {d: (e9[i] > e21[i]) for i, d in enumerate(days) if e21[i] is not None}
    crosses = [d for i, d in enumerate(days) if i and d in state and days[i - 1] in state and state[d] != state[days[i - 1]] and d.isoformat().startswith(YEAR)]
    trading = [d for d in days if d in opts]
    results: list[Result] = []
    for version, min_days in (("A", 1), ("A6", 6)):
        for d in crosses:
            if d not in opts:
                print(f"{version} {d}: no NSE file for the cross day", file=sys.stderr)
                continue
            built = build(d, opts[d], spot[d], state[d], min_days)
            if not built:
                print(f"{version} {d}: no tradable spread", file=sys.stderr)
                continue
            trade, width = built
            exp = trade.position.expiry
            if exp > trading[-1] or exp not in spot:
                print(f"{version} {d}: expiry {exp} not reached yet", file=sys.stderr)
                continue
            results.append(record(version, state[d], trade, spot[d], width, exp, "expiry", settle(trade, spot[exp])))
    # B: always in the direction of the EMAs from the first 2026 cross, rolling at expiry
    for n, d in enumerate(crosses):
        end = crosses[n + 1] if n + 1 < len(crosses) else None
        day = d
        while True:
            if day not in opts or (end is not None and end not in opts):
                print(f"B {day}: no NSE file", file=sys.stderr)
                break
            built = build(day, opts[day], spot[day], state[d], 1)
            if not built:
                print(f"B {day}: no tradable spread", file=sys.stderr)
                break
            trade, width = built
            exp = trade.position.expiry
            if end is not None and end <= exp:
                closed = close_trade(trade, end, opts[end], FILLS, ["cross back"]) if end < exp else None
                net = closed.net_pnl if closed else settle(trade, spot[end])
                results.append(record("B", state[d], trade, spot[day], width, end, "cross back" if closed else "expiry", net))
                break
            if exp > trading[-1] or exp not in spot:
                print(f"B {day}: open, expiry {exp}", file=sys.stderr)
                break
            results.append(record("B", state[d], trade, spot[day], width, exp, "expiry, roll", settle(trade, spot[exp])))
            day = exp
    report(results, trading[-1])


def report(results: list[Result], last: dt.date) -> None:
    names = {
        "A": "A: sell at the cross, expiry next Tuesday (nearest), hold to expiry",
        "A6": "A6: same, but expiry at least 6 days away (today's rule)",
        "B": "B: sell at the cross, roll every expiry until the EMAs cross back",
    }
    print(f"# Option selling on EMA 9/21 crosses, Nifty, {YEAR} (NSE prices to {last})\n")
    print(f"Short strike at least {DISTANCE_PCT}% from spot, hedge {HEDGE_POINTS} points further, 1 lot, all charges in. Rupees per lot.\n")
    for v, title in names.items():
        rows = [r for r in results if r.version == v]
        if not rows:
            continue
        print(f"## {title}\n")
        print("| Entry | Dir | Spot | Sell | Buy | Expiry | Exit | How | Credit (pts) | Max loss ₹ | Net ₹ |")
        print("|---|---|---|---|---|---|---|---|---|---|---|")
        for r in rows:
            kind = "PE" if r.up else "CE"
            print(f"| {r.entry_day} | {'up' if r.up else 'down'} | {r.spot:,.0f} | {r.short:.0f} {kind} | {r.hedge:.0f} {kind} | {r.expiry} | {r.exit_day} | {r.how} | {r.credit_pts:.2f} | {r.max_loss:,.0f} | {r.net:,.0f} |")
        nets = [r.net for r in rows]
        wins = [x for x in nets if x > 0]
        losses = [x for x in nets if x <= 0]
        peak = run = dd = Decimal(0)
        for x in nets:
            run += x
            peak = max(peak, run)
            dd = min(dd, run - peak)
        print(f"\n**{len(rows)} trades, {len(wins)} won ({len(wins) / len(rows):.0%}). Total ₹{sum(nets):,.0f}. "
              f"Average win ₹{(sum(wins) / len(wins) if wins else 0):,.0f}, average loss ₹{(sum(losses) / len(losses) if losses else 0):,.0f}, "
              f"worst trade ₹{min(nets):,.0f}, deepest drop from a high ₹{dd:,.0f}. Max loss per lot when entering: ₹{max(r.max_loss for r in rows):,.0f}.**\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
