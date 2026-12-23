"""Sell a hedged put after a Nifty breakout (or support break): which expiry and strike are safe?
(T4.37)

From the repo root:
    uv run --project backend python strategies/nifty_index_breaks/spreads.py

Signals, from Nifty's daily close (known at the close, priced at that day's NSE closing prices):
  breakout       close above the 20-day high, first in 10 days     -> bull put spread
  support break  close below the 20-day low, first in 10 days      -> bull put spread (fade it)
                                                                    and bear call spread (follow it)
  every day      the same spread opened on every trading day (the baseline: does the signal help?)

Spread: sell the option nearest a target delta (0.12 = the AGENTS.md ceiling, 0.08, 0.05), with
delta from Black-Scholes on that option's own closing price; buy the hedge 200 points further
out, same expiry. Expiry: the first one at least 6 days away ("next week", the only one the
rules allow), or the first at least 11 / 18 days away ("2 weeks" / "3 weeks", research only).
Exit: both legs at the close of the trading day before expiry (the rules close by 15:00 that
day; the close stands in). Fills and charges: the v1 engine (worse of settle/close, 2.5% half
spread and a tick; brokerage, STT, exchange, SEBI, GST, stamp duty).

Data: real NSE option prices 2019-2026 (committed cache). Results per 65 units (one lot today),
first half 2019-2022 vs second half 2023-2026. Past results; not a guarantee.
"""

from __future__ import annotations

import datetime as dt
import math
import sys
from decimal import Decimal
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "nifty50_9_21_ema_cross_spread_cross_pilot" / "research"))
import option_sell as O  # noqa: E402
from fintrade.backtest.trades import Ticket, close_trade, open_trade  # noqa: E402
from fintrade.core.bars import OptionType  # noqa: E402
from fintrade.core.instruments import CreditSpread, Leg, OptionContract, Side  # noqa: E402

LOOK, GAP = 20, 10
WIDTH = Decimal(200)
DELTAS = (0.12, 0.08, 0.05)
EXPIRIES = {"next week (6+ days)": 6, "2 weeks (11+ days)": 11, "3 weeks (18+ days)": 18}
RATE = 0.065
UNITS = 65
SPLIT = dt.date(2023, 1, 1)


def bs(spot: float, k: float, t: float, vol: float, put: bool) -> tuple[float, float]:
    """Black-Scholes price and |delta|."""
    if vol <= 0 or t <= 0:
        return max(0.0, (k - spot) if put else (spot - k)), 0.0
    d1 = (math.log(spot / k) + (RATE + vol * vol / 2) * t) / (vol * math.sqrt(t))
    d2 = d1 - vol * math.sqrt(t)
    n = lambda x: 0.5 * (1 + math.erf(x / math.sqrt(2)))  # noqa: E731
    if put:
        return k * math.exp(-RATE * t) * n(-d2) - spot * n(-d1), n(-d1)
    return spot * n(d1) - k * math.exp(-RATE * t) * n(d2), n(d1)


def delta(spot: float, k: float, t: float, price: float, put: bool) -> float | None:
    lo, hi = 0.01, 3.0
    if price <= bs(spot, k, t, lo, put)[0] or price >= bs(spot, k, t, hi, put)[0]:
        return None
    for _ in range(60):
        mid = (lo + hi) / 2
        if bs(spot, k, t, mid, put)[0] < price:
            lo = mid
        else:
            hi = mid
    return bs(spot, k, t, (lo + hi) / 2, put)[1]


def build(day, bars, spot: float, put: bool, min_days: int, target: float):
    expiries = sorted({c.expiry for c in bars if (c.expiry - day).days >= min_days})
    if not expiries:
        return None
    expiry = expiries[0]
    kind = OptionType.PUT if put else OptionType.CALL
    t = (expiry - day).days / 365
    best = None
    for c, b in bars.items():
        if c.expiry != expiry or c.option_type is not kind or not O.usable(b):
            continue
        k = float(c.strike)
        if (put and k >= spot) or (not put and k <= spot):
            continue
        d = delta(spot, k, t, float(b.mark), put)
        if d is None or d > target:
            continue  # never above the target delta
        if best is None or d > best[0]:
            best = (d, c.strike)
    if best is None:
        return None
    short = best[1]
    hedge_k = short - WIDTH if put else short + WIDTH
    hedge = OptionContract(next(iter(bars)).symbol, expiry, hedge_k, kind)
    if not O.usable(bars.get(hedge)):
        return None
    sym = hedge.symbol
    spread = CreditSpread(Leg(OptionContract(sym, expiry, short, kind), Side.SELL, 1), Leg(hedge, Side.BUY, 1))
    lot = next((b.lot_size for b in bars.values() if b.lot_size), None) or O.infer_lot(bars, expiry)
    return open_trade(Ticket(0, spread, lot, Decimal(0)), day, bars, O.FILLS), best[0]


def md(t: pd.DataFrame) -> str:
    """A markdown table without the optional tabulate package."""
    cols = list(t.columns)
    lines = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
    lines += ["| " + " | ".join(str(v) for v in r) + " |" for r in t.itertuples(index=False)]
    return "\n".join(lines)


def signals(spot: dict) -> dict[str, list[dt.date]]:
    df = pd.read_csv(O.DATA / "nifty50_daily.csv", parse_dates=["day"], index_col="day")
    hi, lo = df.high.shift().rolling(LOOK).max(), df.low.shift().rolling(LOOK).min()
    up, dn = df.close > hi, df.close < lo
    up &= ~up.shift().rolling(GAP).max().fillna(0).astype(bool)
    dn &= ~dn.shift().rolling(GAP).max().fillna(0).astype(bool)
    return {"breakout": [d.date() for d in df.index[up]], "support break": [d.date() for d in df.index[dn]],
            "every day": [d.date() for d in df.index]}


def main() -> None:
    spot = O.load_spot()
    sig = signals(spot)
    opts: dict = {}
    for y in range(2019, 2027):
        O.YEAR = str(y)
        opts.update(O.load_options())
    days = sorted(opts)
    prev_day = {days[i]: days[i - 1] for i in range(1, len(days))}
    rows = []
    plans = [("breakout", True), ("support break", True), ("support break", False), ("every day", True)]
    for name, put in plans:
        for d in sig[name]:
            if d not in opts or d not in spot:
                continue
            for exp_name, min_days in EXPIRIES.items():
                for target in DELTAS:
                    built = build(d, opts[d], spot[d], put, min_days, target)
                    if not built:
                        continue
                    trade, dl = built
                    exp = trade.position.expiry
                    exit_day = max((x for x in days if x < exp), default=None)
                    if exit_day is None or exit_day <= d or exp > days[-1]:
                        continue
                    try:
                        closed = close_trade(trade, exit_day, opts[exit_day], O.FILLS, ["day before expiry"])
                    except Exception:
                        continue  # a leg did not trade that day
                    legs = trade.position.legs
                    credit = float(trade.entry_prices[legs[0].contract] - trade.entry_prices[legs[1].contract])
                    per = float(closed.net_pnl) * UNITS / trade.lot_size
                    k = float(legs[0].contract.strike)
                    window = [x for x in days if d < x <= exit_day]
                    touched = any((spot.get(x, 1e9) <= k) if put else (spot.get(x, 0) >= k) for x in window)
                    rows.append({"signal": name, "spread": "put spread" if put else "call spread", "expiry": exp_name,
                                 "delta": target, "day": d, "half": "2019–22" if d < SPLIT else "2023–26",
                                 "dist%": 100 * abs(k / spot[d] - 1), "credit": credit, "pnl": per,
                                 "maxloss": (float(WIDTH) - credit) * UNITS, "touched": touched,
                                 "lot": trade.lot_size})
    df = pd.DataFrame(rows)
    df.to_csv(HERE / "spreads_trades.csv.gz", index=False, float_format="%.2f")
    out = ["# Hedged option selling after Nifty breaks: which expiry and strike are safe? (2019–2026)\n",
           "Real NSE closing prices, all costs, exit at the close the day before expiry. Rupees per 65 units "
           "(one lot). Hedge 200 points further out. Only **next week (6+ days)** is allowed by AGENTS.md; "
           "2 and 3 weeks are research only. 'Closed below max' = the short strike was crossed at a daily close "
           "during the trade.\n"]

    def summ(g: pd.DataFrame) -> pd.Series:
        return pd.Series({"trades": len(g), "won %": round(100 * (g.pnl > 0).mean()),
                          "avg credit pts": round(g.credit.mean(), 1), "avg distance %": round(g["dist%"].mean(), 1),
                          "avg ₹/trade": round(g.pnl.mean()), "worst ₹": round(g.pnl.min()),
                          "short crossed %": round(100 * g.touched.mean()),
                          "₹ won per ₹ risked": round(g.pnl.sum() / g.maxloss.sum(), 3)})

    for (sg, sp), part in df.groupby(["signal", "spread"], sort=False):
        out.append(f"\n## {sg}: {sp}\n")
        t = part.groupby(["expiry", "delta", "half"], sort=False).apply(summ, include_groups=False).reset_index()
        out.append(md(t))
    text = "\n".join(out) + "\n"
    (HERE / "spreads_results.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
