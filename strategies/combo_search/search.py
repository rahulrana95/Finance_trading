"""Search many option-selling combinations on real NSE prices, then walk forward.

Run from the repo root (v1 engine for fills and charges):
    uv run --project backend python strategies/combo_search/search.py simulate   # trades for every combo, every year
    uv run --project backend python strategies/combo_search/search.py report     # walk-forward + ranking -> results.md

Data: Nifty daily closes and India VIX (nifty50_9_21_ema_cross_spread_cross_pilot/data) and the Nifty
option cache data/nse_options/nifty_options_<year>.csv.gz (built from NSE bhavcopies).

A combo is signal x filter x distance x width x expiry x exit x crash hedge:
  signals (decided at a day's close, entered at that close):
    EMA_UP    EMA 9 crosses above EMA 21                  -> bull put spread
    MACD_UP   MACD histogram closes green after red        -> bull put spread
    TREND_UP  EMA_UP or MACD_UP                            -> bull put spread
    EMA_DN    EMA 9 crosses below EMA 21                   -> bear call spread
    MACD_DN   MACD histogram closes red after green        -> bear call spread
    WEEK_DIR  every expiry day: put spread if EMA 9 > EMA 21, else call spread
    WEEK_PUT  every expiry day: bull put spread
    WEEK_IC   every expiry day: iron condor (put spread + call spread)
  filters: none | sma50 (puts only above the 50-day average, calls only below)
           | ret20 (puts only if Nifty is up over 20 days, calls only if down)
  distance: short strike 0 (ATM), 0.5, 1, 1.5, 2 or 3% from the close
  width: hedge 100 or 200 points beyond the short strike
  expiry: near (nearest after the signal day) or 6d (first expiry 6+ days away)
  exit: hold (to expiry) | stop2 (close when the spread costs 2x the credit)
        | tp50 (close at half the credit left, or at the 2x stop)
  crash hedge: none | far3 / far5: also buy one put (call for call spreads) per spread
        unit, 3% / 5% out of the money, in the first expiry 21+ days away; sold when the
        spread is closed. This is the "Rs 1 L, 3 weeks out" idea, scaled per lot.
Size: SIZE_UNITS (7,500) units on every trade, Rs 50 L capital. A 200-point spread that size
uses about the whole Rs 50 L margin, so a combo holds ONE position at a time: a new entry
only after the previous one is closed (the two sides of an iron condor count as one).
Daily closes only: stops fill at the close.
Fills: engine model (worse of settle and close, minus a 2.5% half-spread and 1 tick).
Charges: brokerage, STT, exchange, SEBI, GST, stamp duty on every leg.

Results are in R: trade P&L / (spread max loss + hedge premium). Yearly ROI on capital =
f x (sum of R in the year), where f = the share of capital put at risk on each trade.
"""

from __future__ import annotations

import csv
import datetime as dt
import gzip
import itertools
import statistics as st
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "strategies" / "nifty50_9_21_ema_cross_spread_cross_pilot" / "research"))

import option_sell as O  # noqa: E402
from fintrade.backtest.trades import close_trade, open_trade  # noqa: E402
from fintrade.core.bars import OptionType  # noqa: E402
from fintrade.core.charges import order_charges  # noqa: E402
from fintrade.core.instruments import CreditSpread, Leg, OptionContract, Side  # noqa: E402
from fintrade.backtest.trades import Ticket  # noqa: E402

YEARS = list(range(2019, 2027))
SIGNALS = ["EMA_UP", "MACD_UP", "TREND_UP", "EMA_DN", "MACD_DN", "WEEK_DIR", "WEEK_PUT", "WEEK_IC"]
FILTERS = ["none", "sma50", "ret20"]
DISTS = ["0", "0.5", "1", "1.5", "2", "3"]
WIDTHS = [100, 200]
EXPIRIES = {"near": 1, "6d": 6}
EXITS = ["hold", "stop2", "tp50"]
HEDGES = {"none": None, "far3": 3.0, "far5": 5.0}
UNITS = 65
SIZE_UNITS = 7_500  # the owner's size: about 115 lots of 65, every trade
CAPITAL = 5_000_000  # Rs 50 L
TARGET = 20.0  # % a year
TRADES = HERE / "trades.csv.gz"


# ---------- signals ----------
def market():
    spot = O.load_spot()
    days = sorted(spot)
    c = [spot[d] for d in days]
    e9, e21 = O.ema(c, 9), O.ema(c, 21)
    e12, e26 = O.ema(c, 12), O.ema(c, 26)
    line = [None if e26[i] is None else e12[i] - e26[i] for i in range(len(c))]
    k = next(i for i, v in enumerate(line) if v is not None)
    sig = [None] * k + O.ema(line[k:], 9)
    hist = [None if sig[i] is None else line[i] - sig[i] for i in range(len(c))]
    info = {}
    for i in range(50, len(days)):
        if e21[i - 1] is None or hist[i - 1] is None:
            continue
        info[days[i]] = {
            "close": c[i],
            "ema_up": e9[i] > e21[i],
            "ema_x_up": e9[i] > e21[i] and e9[i - 1] <= e21[i - 1],
            "ema_x_dn": e9[i] < e21[i] and e9[i - 1] >= e21[i - 1],
            "macd_up": hist[i - 1] < 0 < hist[i],
            "macd_dn": hist[i - 1] > 0 > hist[i],
            "above50": c[i] > sum(c[i - 49:i + 1]) / 50,
            "ret20_up": c[i] > c[i - 20],
        }
    return spot, info


def entries(info: dict, day: dt.date, expiry_days: set[dt.date]) -> list[tuple[str, str]]:
    """(signal, side) pairs firing on `day`. side: P = put spread, C = call spread."""
    m = info[day]
    out = []
    if m["ema_x_up"]:
        out += [("EMA_UP", "P"), ("TREND_UP", "P")]
    if m["macd_up"]:
        out += [("MACD_UP", "P")] + ([] if m["ema_x_up"] else [("TREND_UP", "P")])
    if m["ema_x_dn"]:
        out.append(("EMA_DN", "C"))
    if m["macd_dn"]:
        out.append(("MACD_DN", "C"))
    if day in expiry_days:
        out += [("WEEK_DIR", "P" if m["ema_up"] else "C"), ("WEEK_PUT", "P"), ("WEEK_IC", "P"), ("WEEK_IC", "C")]
    return out


def passes(info: dict, day: dt.date, side: str, flt: str) -> bool:
    m = info[day]
    if flt == "sma50":
        return m["above50"] if side == "P" else not m["above50"]
    if flt == "ret20":
        return m["ret20_up"] if side == "P" else not m["ret20_up"]
    return True


# ---------- one trade ----------
def build(day, bars, spot, side, dist, width, min_days):
    O.DISTANCE_PCT = Decimal(dist)
    O.HEDGE_POINTS = Decimal(width)
    return O.build(day, bars, spot, side == "P", min_days)


def exit_trade(trade, credit, opts, trading, exp, exit_rule, spot_exp):
    """(exit_day, net rupees) for one spread."""
    legs = trade.position.legs
    if exit_rule != "hold":
        for d in [x for x in trading if trade.entry_day < x < exp]:
            bars = opts[d]
            b0, b1 = bars.get(legs[0].contract), bars.get(legs[1].contract)
            if b0 is None or b1 is None:
                continue
            cost = b0.mark - b1.mark
            if cost >= 2 * credit or (exit_rule == "tp50" and cost <= credit / 2):
                try:
                    return d, close_trade(trade, d, bars, O.FILLS, [exit_rule]).net_pnl
                except Exception:  # noqa: BLE001 (a leg not tradable that day: keep holding)
                    continue
    return exp, O.settle(trade, spot_exp)


def hedge_pnl(day, exit_day, opts, spot, side, pct, lot):
    """Net rupees for one far put (call) per spread unit, bought at entry, sold at exit."""
    bars = opts[day]
    kind = OptionType.PUT if side == "P" else OptionType.CALL
    far = sorted({c.expiry for c in bars if (c.expiry - day).days >= 21})
    if not far:
        return None
    exp = far[0]
    target = spot * (1 - pct / 100) if side == "P" else spot * (1 + pct / 100)
    strikes = [c.strike for c, b in bars.items() if c.expiry == exp and c.option_type is kind and O.usable(b)]
    if not strikes:
        return None
    k = min(strikes, key=lambda s: abs(float(s) - target))
    con = OptionContract(next(iter(bars)).symbol, exp, k, kind)
    buy = O.FILLS.fill(bars[con], Side.BUY)
    cost = buy * lot + order_charges(Side.BUY, buy, lot, day).total
    later = opts.get(exit_day, {}).get(con)
    if later is None or later.mark <= 0:
        return -cost, buy * lot
    sell = O.FILLS.fill(later, Side.SELL)
    return sell * lot - order_charges(Side.SELL, sell, lot, exit_day).total - cost, buy * lot


# ---------- simulate ----------
def simulate() -> None:
    spot, info = market()
    out = gzip.open(TRADES, "wt", newline="")
    w = csv.writer(out)
    w.writerow(["year", "signal", "side", "filter_sma50", "filter_ret20", "day", "dist", "width", "expiry",
                "exit", "hedge", "expiry_day", "exit_day", "credit", "lot", "spread_net", "spread_max_loss",
                "hedge_net", "hedge_premium"])
    for year in YEARS:
        opts = {}
        for y in (year, year + 1):
            O.YEAR = str(y)
            try:
                opts.update(O.load_options())
            except FileNotFoundError:
                pass
        trading = sorted(opts)
        expiry_days = {c.expiry for d in trading for c in opts[d]}
        n = 0
        for day in [d for d in trading if d.year == year and d in info]:
            fired = entries(info, day, expiry_days)
            for side in sorted({s for _, s in fired}):
                sigs = sorted({g for g, s in fired if s == side})
                for dist, width, (ename, md) in itertools.product(DISTS, WIDTHS, EXPIRIES.items()):
                    built = build(day, opts[day], spot[day], side, dist, width, md)
                    if not built:
                        continue
                    trade, wpts = built
                    exp = trade.position.expiry
                    if exp > trading[-1] or exp not in spot:
                        continue
                    legs = trade.position.legs
                    credit = trade.entry_prices[legs[0].contract] - trade.entry_prices[legs[1].contract]
                    max_loss = (wpts - credit) * trade.lot_size
                    for ex in EXITS:
                        exit_day, net = exit_trade(trade, credit, opts, trading, exp, ex, spot[exp])
                        for hname, pct in HEDGES.items():
                            h = (0, 0) if pct is None else hedge_pnl(day, exit_day, opts, spot[day], side, pct, trade.lot_size)
                            if h is None:
                                continue
                            for sig in sigs:
                                w.writerow([year, sig, side, passes(info, day, side, "sma50"), passes(info, day, side, "ret20"),
                                            day, dist, width, ename, ex, hname, exp, exit_day, f"{credit:.2f}",
                                            trade.lot_size, f"{net:.2f}", f"{max_loss:.2f}", f"{h[0]:.2f}", f"{h[1]:.2f}"])
                                n += 1
        print(f"{year}: {n} trade rows", flush=True)
        del opts
    out.close()


# ---------- report ----------
def load_trades():
    rows = []
    with gzip.open(TRADES, "rt", newline="") as f:
        for r in csv.DictReader(f):
            r["year"] = int(r["year"])
            r["day"] = dt.date.fromisoformat(r["day"])
            for k in ("spread_net", "spread_max_loss", "hedge_net", "hedge_premium"):
                r[k] = float(r[k])
            r["lot"] = int(r["lot"])
            rows.append(r)
    return rows


def combos(rows):
    """{combo: {year: [(R, rupees per 65 units, exit_day), ...]}}, filters applied, one position at a time."""
    groups = defaultdict(list)
    for r in rows:
        for flt in FILTERS:
            if flt != "none" and r[f"filter_{flt}"] != "True":
                continue
            groups[(r["signal"], flt, r["dist"], r["width"], r["expiry"], r["exit"], r["hedge"])].append(r)
    out = {}
    for key, rs in groups.items():
        rs.sort(key=lambda r: (r["day"], r["side"]))
        busy_until = dt.date.min
        open_day = None
        years: dict = defaultdict(list)
        for r in rs:
            same_condor = key[0] == "WEEK_IC" and r["day"] == open_day
            if r["day"] < busy_until and not same_condor:
                continue
            ex = dt.date.fromisoformat(r["exit_day"])
            busy_until = max(busy_until, ex) if same_condor else ex
            open_day = r["day"]
            risk = r["spread_max_loss"] + r["hedge_premium"]
            net = r["spread_net"] + r["hedge_net"]
            years[r["year"]].append((net / risk, net * UNITS / r["lot"], r["day"]))
        out[key] = years
    return out


def year_sum(c, y):
    return sum(t[0] for t in c.get(y, []))


def roi(c, y):
    """% on Rs 50 L in year y at 7,500 units a trade."""
    return sum(t[1] for t in c.get(y, [])) * SIZE_UNITS / UNITS / CAPITAL * 100


def worst_trade(c, years):
    vals = [t[1] * SIZE_UNITS / UNITS for y in years for t in c.get(y, [])]
    return min(vals) if vals else 0.0


def worst_dd(rs):
    run = peak = dd = 0.0
    for t in rs:
        run += t[1] * SIZE_UNITS / UNITS / CAPITAL * 100
        peak = max(peak, run)
        dd = min(dd, run - peak)
    return dd


def score(c, years):
    sums = [roi(c, y) for y in years]
    if any(len(c.get(y, [])) == 0 for y in years):
        return float("-inf")
    return st.mean(sums) - (st.pstdev(sums) if len(sums) > 1 else 0)


def row_for(k, c, years):
    rois = [roi(c, y) for y in years]
    hit = sum(r >= TARGET for r in rois)
    return ("| " + " | ".join(map(str, k)) + f" | {sum(len(c.get(y, [])) for y in years)} | "
            + " | ".join(f"{r:+.1f}%" for r in rois)
            + f" | {hit} of {len(years)} | {min(rois):+.1f}% | Rs {worst_trade(c, years) / 1e5:,.1f} L |")


def report(years: list[int] | None = None) -> None:
    years = years or YEARS
    allc = combos(load_trades())
    head = ("| Signal | Filter | Dist % | Width | Expiry | Exit | Hedge | Trades | " + " | ".join(str(y) for y in years)
            + " | Years 20%+ | Worst year | Worst trade |")
    sep = "|---|---|---|---|---|---|---|---|" + "---|" * len(years) + "---|---|---|"
    o = [f"# Combination search on real NSE option prices, {years[0]}-{years[-1]}\n",
         f"{len(allc):,} combinations. Every trade 7,500 units (about 115 lots), one position at a time, "
         "ROI on Rs 50 L, all charges in.\n"]
    full = sorted(allc, key=lambda k: score(allc[k], years), reverse=True)
    o += ["## Best on all years at once (in-sample: picked after seeing the results, over-fitted)\n", head, sep]
    o += [row_for(k, allc[k], years) for k in full[:20]]
    hits = sorted(allc, key=lambda k: (sum(roi(allc[k], y) >= TARGET for y in years), min(roi(allc[k], y) for y in years)),
                  reverse=True)
    o += ["\n## Most years at 20% or more (in-sample)\n", head, sep]
    o += [row_for(k, allc[k], years) for k in hits[:10]]
    o += ["\n## Walk-forward (honest): each year traded with the best combo of the years before it\n",
          "| Year | Chosen combo (signal, filter, dist, width, expiry, exit, hedge) | Trades | ROI on Rs 50 L | "
          "Worst drop in the year | Worst trade |", "|---|---|---|---|---|---|"]
    oos = []
    for y in years[2:]:
        train = [t for t in years if t < y]
        best = max(allc, key=lambda k: score(allc[k], train))
        c = allc[best]
        r = roi(c, y)
        oos.append(r)
        o.append(f"| {y} | {', '.join(map(str, best))} | {len(c.get(y, []))} | {r:+.1f}% | "
                 f"{worst_dd(c.get(y, [])):+.1f}% | Rs {worst_trade(c, [y]) / 1e5:,.1f} L |")
    o.append(f"\n**Out-of-sample years {len(oos)}: 20%+ in {sum(r >= TARGET for r in oos)}, positive in "
             f"{sum(r > 0 for r in oos)}, average {st.mean(oos):+.1f}%, worst {min(oos):+.1f}%.**\n")
    # the same, but only over the small family chosen BEFORE the 2019-2024 option prices
    # were seen: put side, nearest expiry, hold, 200 wide, no hedge, 1-2% away
    fam = [k for k in allc if k[0] in ("EMA_UP", "MACD_UP", "TREND_UP") and k[2] in ("1", "1.5", "2")
           and k[3] == "200" and k[4] == "near" and k[5] == "hold" and k[6] == "none"]
    o += [f"## Walk-forward inside the pre-chosen family ({len(fam)} combos: our 3 algos, put side, 1-2%, "
          "nearest expiry, hold)\n",
          "| Year | Chosen combo | Trades | ROI on Rs 50 L | Worst trade |", "|---|---|---|---|---|"]
    fo = []
    for y in years[2:]:
        train = [t for t in years if t < y]
        best = max(fam, key=lambda k: score(allc[k], train))
        r = roi(allc[best], y)
        fo.append(r)
        o.append(f"| {y} | {', '.join(map(str, best[:3]))} | {len(allc[best].get(y, []))} | {r:+.1f}% | "
                 f"Rs {worst_trade(allc[best], [y]) / 1e5:,.1f} L |")
    o.append(f"\n**{len(fo)} years: 20%+ in {sum(r >= TARGET for r in fo)}, positive in {sum(r > 0 for r in fo)}, "
             f"average {st.mean(fo):+.1f}%, worst {min(fo):+.1f}%.**\n")
    (HERE / "results.md").write_text("\n".join(o) + "\n")
    print("\n".join(o))


if __name__ == "__main__":
    {"simulate": simulate, "report": report}[sys.argv[1]]()
