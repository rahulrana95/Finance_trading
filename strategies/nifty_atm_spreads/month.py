"""4-week (monthly) credit spreads on Nifty after trend signals: does any combo sustain? (T4.39)
RESEARCH ONLY: AGENTS.md section 1 allows next-week expiry only (and ATM breaks the 0.12 delta
limit), so nothing here may be traded or added to the app unless the owner changes those rules.

From the repo root:
    uv run --project backend python strategies/nifty_atm_spreads/month.py

Expiry: the first one at least 25 days away (about 4 weeks). Strike: ATM, or the put/call
nearest delta 0.12 (never above). Hedge 200 points further out. Real NSE closing prices, v1
engine fills and charges, held to expiry and settled at intrinsic value.

Signals (trend family the owner asked about): EMA 9 vs 21, price vs SMA 20 and SMA 200,
SMA 20 vs SMA 200, MACD(12,26,9) vs its signal line and vs zero. Bull signals -> sell a put
spread, bear signals -> sell a call spread. Combos of 1, 2 and 3 signals.

One trade per expiry: the first day the combo is true in each expiry cycle, so overlapping
4-week trades are not counted many times. Ranked on 2019-2022, checked on 2023-2026.
"""

from __future__ import annotations

import datetime as dt
import itertools
import sys
from decimal import Decimal
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "nifty_index_breaks"))
import search as S  # noqa: E402
from fintrade.core.errors import DataError  # noqa: E402
import spreads as SP  # noqa: E402

O = S.O
MIN_DAYS = 25
SPLIT = dt.date(2023, 1, 1)
UNITS = 65


def build_delta(day, bars, spot: float, put: bool):
    SP.WIDTH = S.WIDTH
    built = SP.build(day, bars, spot, put, MIN_DAYS, 0.12)
    return built[0] if built else None


def trades() -> pd.DataFrame:
    cache = HERE / "month_trades.csv.gz"
    if cache.exists():
        return pd.read_csv(cache, parse_dates=["day"])
    spot = O.load_spot()
    opts: dict = {}
    for y in range(2019, 2027):
        O.YEAR = str(y)
        opts.update(O.load_options())
    last = max(opts)
    rows = []
    for d in sorted(opts):
        if d not in spot:
            continue
        for strike, fn in (("ATM", lambda d, b, s, p: S.build(d, b, s, p, MIN_DAYS)), ("delta 0.12", build_delta)):
            for put in (True, False):
                try:
                    t = fn(d, opts[d], spot[d], put)
                except DataError:
                    continue  # impossible prices in an illiquid contract (credit above width)
                if t is None or t.position.expiry > last or t.position.expiry not in spot:
                    continue
                legs = t.position.legs
                credit = float(t.entry_prices[legs[0].contract] - t.entry_prices[legs[1].contract])
                net = float(O.settle(t, spot[t.position.expiry])) * UNITS / t.lot_size
                rows.append({"day": pd.Timestamp(d), "strike": strike, "side": "put" if put else "call",
                             "expiry": t.position.expiry.isoformat(), "dist%": 100 * abs(float(legs[0].contract.strike) / spot[d] - 1),
                             "credit": credit, "pnl": net, "risk": (float(S.WIDTH) - credit) * UNITS})
    df = pd.DataFrame(rows)
    df.to_csv(cache, index=False, float_format="%.2f")
    return df


def signals() -> pd.DataFrame:
    n = pd.read_csv(O.DATA / "nifty50_daily.csv", parse_dates=["day"], index_col="day")
    c = n.close
    e9, e21 = c.ewm(span=9, adjust=False).mean(), c.ewm(span=21, adjust=False).mean()
    s20, s200 = c.rolling(20).mean(), c.rolling(200).mean()
    macd = c.ewm(span=12, adjust=False).mean() - c.ewm(span=26, adjust=False).mean()
    sig = macd.ewm(span=9, adjust=False).mean()
    bull = {"EMA 9 > 21": e9 > e21, "close > SMA 20": c > s20, "close > SMA 200": c > s200,
            "SMA 20 > SMA 200": s20 > s200, "MACD > signal": macd > sig, "MACD > 0": macd > 0}
    bear = {"EMA 9 < 21": e9 < e21, "close < SMA 20": c < s20, "close < SMA 200": c < s200,
            "SMA 20 < SMA 200": s20 < s200, "MACD < signal": macd < sig, "MACD < 0": macd < 0}
    f = pd.DataFrame({**bull, **bear})
    f.index = f.index.normalize()
    return f, list(bull), list(bear)


def first_per_expiry(x: pd.DataFrame) -> pd.DataFrame:
    return x.sort_values("day").groupby("expiry", as_index=False).first()


def main() -> None:
    t = trades()
    f, bull, bear = signals()
    t = t.join(f, on="day")
    out = ["# 4-week Nifty credit spreads after trend signals (2019–2026)\n",
           "**Research only**: the rules allow next-week expiry only, and ATM breaks the 0.12 delta limit. "
           "Expiry ≥ 25 days, hedge 200 points out, real NSE closing prices, all costs, held to expiry, rupees per 65 units. "
           "One trade per expiry (first signal day in each cycle). Combos ranked on 2019–22, checked on 2023–26.\n"]
    luck = []
    for strike in ("ATM", "delta 0.12"):
        for side, names in (("put", bull), ("call", bear)):
            s = t[(t.strike == strike) & (t.side == side)]
            every = first_per_expiry(s)
            tr0, te0 = every[every.day.dt.date < SPLIT], every[every.day.dt.date >= SPLIT]
            out.append(f"\n## Sell {strike} {side} spread, 4 weeks ({'Nifty stays up' if side == 'put' else 'Nifty stays down'})\n")
            out.append(f"No signal (first day of each cycle): 2019–22 {len(tr0)} trades, {100 * (tr0.pnl > 0).mean():.0f}% won, "
                       f"{tr0.pnl.mean():+.0f} ₹ avg; 2023–26 {len(te0)} trades, {100 * (te0.pnl > 0).mean():.0f}% won, "
                       f"{te0.pnl.mean():+.0f} ₹ avg. Average credit {s.credit.mean():.0f} pts, short {s['dist%'].mean():.1f}% away.\n")
            scored = []
            for k in (1, 2, 3):
                for cmb in itertools.combinations(names, k):
                    m = np.logical_and.reduce([s[c].fillna(False).values for c in cmb])
                    x = first_per_expiry(s[m])
                    a, b = x[x.day.dt.date < SPLIT], x[x.day.dt.date >= SPLIT]
                    if len(a) < 12 or len(b) < 8:
                        continue
                    scored.append((a.pnl.mean(), cmb, a, b))
            scored.sort(key=lambda z: -z[0])
            rows, kept = [], 0
            for _, cmb, a, b in scored[:8]:
                ok = b.pnl.mean() > 0
                kept += ok
                rows.append([" + ".join(cmb), len(a), f"{100 * (a.pnl > 0).mean():.0f}", f"{a.pnl.mean():+.0f}",
                             len(b), f"{100 * (b.pnl > 0).mean():.0f}", f"{b.pnl.mean():+.0f}", f"{b.pnl.min():+.0f}",
                             f"{a.pnl.sum() + b.pnl.sum():+.0f}", "✅" if ok else ""])
            share = np.mean([b.pnl.mean() > 0 for _, _, _, b in scored]) if scored else float("nan")
            luck.append([strike, side, f"{kept} of {min(8, len(scored))}", f"{100 * share:.0f}%"])
            out.append(S.md(pd.DataFrame(rows, columns=["signals", "train trades", "train won %", "train ₹ avg", "test trades",
                                                        "test won %", "test ₹ avg", "test worst ₹", "total ₹ 2019–26", "profitable in test"])))
    out.append("\n## Luck check\n")
    out.append(S.md(pd.DataFrame(luck, columns=["strike", "sell", "top combos profitable in test", "all combos profitable in test"])))
    out.append("\nAbout 48 expiries per half, so each combo has 12–45 trades: ±10–15 points of error on every win rate. "
               "Past results; not a guarantee.")
    text = "\n".join(out) + "\n"
    (HERE / "month_results.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
