"""ATM credit spreads on Nifty: is there a pattern after which Nifty reliably stays up (sell an
ATM put spread) or stays down (sell an ATM call spread) until expiry? (T4.38) RESEARCH ONLY:
an ATM short leg has delta about 0.5, above the 0.12 hard limit in AGENTS.md section 1, so
nothing here may be traded or added to the app unless the owner changes that limit.

From the repo root:
    uv run --project backend python strategies/nifty_atm_spreads/search.py

Every trading day 2019-2026, priced at that day's NSE closing prices (v1 engine fills and
charges): sell the strike nearest Nifty's close, buy the one 200 points further out, same
expiry; held to expiry and settled at intrinsic value with STT on exercise.
Expiry: "nearest" (first expiry at least 1 day away) or "next week" (at least 6 days away).

Patterns: 18 conditions known at the close, alone and in pairs (171 per side and expiry).
They are ranked on 2019-2022 only (profit per rupee at risk, at least 20 trades), and the top
ones are then checked on 2023-2026. With this many tries some will look good by luck, so the
report also counts how many top-ranked patterns stayed profitable in the test years.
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
sys.path.insert(0, str(HERE.parent / "nifty50_9_21_ema_cross_spread_cross_pilot" / "research"))
import option_sell as O  # noqa: E402
from fintrade.backtest.trades import Ticket, open_trade  # noqa: E402
from fintrade.core.bars import OptionType  # noqa: E402
from fintrade.core.instruments import CreditSpread, Leg, OptionContract, Side  # noqa: E402

WIDTH = Decimal(200)
UNITS = 65
SPLIT = dt.date(2023, 1, 1)
EXPIRIES = {"nearest": 1, "next week": 6}
TOP = 10


def md(t: pd.DataFrame) -> str:
    cols = list(t.columns)
    return "\n".join(["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
                     + ["| " + " | ".join(str(v) for v in r) + " |" for r in t.itertuples(index=False)])


def build(day, bars, spot: float, put: bool, min_days: int):
    expiries = sorted({c.expiry for c in bars if (c.expiry - day).days >= min_days})
    if not expiries:
        return None
    exp = expiries[0]
    kind = OptionType.PUT if put else OptionType.CALL
    strikes = sorted({c.strike for c, b in bars.items() if c.expiry == exp and c.option_type is kind and O.usable(b)})
    if not strikes:
        return None
    short = min(strikes, key=lambda k: abs(float(k) - spot))
    hedge_k = short - WIDTH if put else short + WIDTH
    sym = next(iter(bars)).symbol
    hedge = OptionContract(sym, exp, hedge_k, kind)
    if not O.usable(bars.get(hedge)):
        return None
    spread = CreditSpread(Leg(OptionContract(sym, exp, short, kind), Side.SELL, 1), Leg(hedge, Side.BUY, 1))
    lot = next((b.lot_size for b in bars.values() if b.lot_size), None) or O.infer_lot(bars, exp)
    return open_trade(Ticket(0, spread, lot, Decimal(0)), day, bars, O.FILLS)


def trades() -> pd.DataFrame:
    cache = HERE / "atm_trades.csv.gz"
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
        for exp_name, min_days in EXPIRIES.items():
            for put in (True, False):
                t = build(d, opts[d], spot[d], put, min_days)
                if t is None or t.position.expiry > last or t.position.expiry not in spot:
                    continue
                legs = t.position.legs
                credit = float(t.entry_prices[legs[0].contract] - t.entry_prices[legs[1].contract])
                net = float(O.settle(t, spot[t.position.expiry])) * UNITS / t.lot_size
                rows.append({"day": pd.Timestamp(d), "expiry_kind": exp_name, "side": "put" if put else "call",
                             "days": (t.position.expiry - d).days, "credit": credit, "pnl": net,
                             "risk": (float(WIDTH) - credit) * UNITS})
    df = pd.DataFrame(rows)
    df.to_csv(cache, index=False, float_format="%.2f")
    return df


def conditions() -> pd.DataFrame:
    n = pd.read_csv(O.DATA / "nifty50_daily.csv", parse_dates=["day"], index_col="day")
    vix = pd.read_csv(O.DATA / "india_vix_daily.csv", parse_dates=["day"], index_col="day").close.reindex(n.index).ffill()
    c = n.close
    d = c.diff()
    rsi = lambda k: 100 - 100 / (1 + d.clip(lower=0).ewm(alpha=1 / k, adjust=False).mean()  # noqa: E731
                                 / (-d.clip(upper=0)).ewm(alpha=1 / k, adjust=False).mean())
    e9, e21 = c.ewm(span=9, adjust=False).mean(), c.ewm(span=21, adjust=False).mean()
    hi20, lo20 = n.high.shift().rolling(20).max(), n.low.shift().rolling(20).min()
    down = (d < 0).astype(int)
    streak = down.groupby((down != down.shift()).cumsum()).cumsum() * down
    up_ = (d > 0).astype(int)
    ustreak = up_.groupby((up_ != up_.shift()).cumsum()).cumsum() * up_
    f = pd.DataFrame(index=n.index)
    f["above 200-day"] = c > c.rolling(200).mean()
    f["below 200-day"] = c < c.rolling(200).mean()
    f["EMA 9 > 21"] = e9 > e21
    f["EMA 9 < 21"] = e9 < e21
    f["RSI(2) < 10"] = rsi(2) < 10
    f["RSI(2) > 90"] = rsi(2) > 90
    f["RSI(14) < 40"] = rsi(14) < 40
    f["RSI(14) > 65"] = rsi(14) > 65
    f["3+ down days"] = streak >= 3
    f["3+ up days"] = ustreak >= 3
    f["fell > 1% today"] = c.pct_change() < -0.01
    f["rose > 1% today"] = c.pct_change() > 0.01
    f["VIX > 18"] = vix > 18
    f["VIX < 13"] = vix < 13
    f["VIX rose 10%+ in 5 days"] = vix / vix.shift(5) > 1.10
    f["close above 20-day high"] = c > hi20
    f["close below 20-day low"] = c < lo20
    f["5 days up > 2%"] = c / c.shift(5) > 1.02
    f.index = f.index.normalize()
    return f


def main() -> None:
    t = trades()
    f = conditions()
    t = t.join(f, on="day")
    names = list(f.columns)
    combos = [(a,) for a in names] + list(itertools.combinations(names, 2))
    out = ["# Nifty ATM credit spreads: any pattern that reliably pays? (2019–2026)\n",
           "**Research only.** An ATM short leg has delta ≈ 0.5; AGENTS.md allows at most 0.12. "
           "Real NSE closing prices, all costs, held to expiry. ATM short, hedge 200 points out. Rupees per 65 units. "
           f"Patterns ranked on 2019–2022 (at least 20 trades), top {TOP} checked on 2023–2026.\n"]
    summary = []
    for exp_name in EXPIRIES:
        for side in ("put", "call"):
            s = t[(t.expiry_kind == exp_name) & (t.side == side)]
            tr, te = s[s.day.dt.date < SPLIT], s[s.day.dt.date >= SPLIT]
            base = lambda x: f"{len(x)} trades, {100 * (x.pnl > 0).mean():.0f}% won, {x.pnl.mean():+.0f} ₹ avg"  # noqa: E731
            out.append(f"\n## {exp_name} expiry, sell ATM {side} spread ({'bet Nifty stays up' if side == 'put' else 'bet Nifty stays down'})\n")
            out.append(f"Every day: 2019–22 {base(tr)}; 2023–26 {base(te)}. Average credit {s.credit.mean():.0f} pts on 200 wide.\n")
            scored = []
            for cmb in combos:
                m_tr = np.logical_and.reduce([tr[c].fillna(False).values for c in cmb])
                m_te = np.logical_and.reduce([te[c].fillna(False).values for c in cmb])
                a, b = tr[m_tr], te[m_te]
                if len(a) < 20:
                    continue
                scored.append((a.pnl.sum() / a.risk.sum(), cmb, a, b))
            scored.sort(key=lambda x: -x[0])
            rows, kept = [], 0
            for score, cmb, a, b in scored[:TOP]:
                ok = len(b) >= 10 and b.pnl.mean() > 0
                kept += ok
                rows.append([" + ".join(cmb), len(a), f"{100 * (a.pnl > 0).mean():.0f}", f"{a.pnl.mean():+.0f}",
                             len(b), f"{100 * (b.pnl > 0).mean():.0f}" if len(b) else "-", f"{b.pnl.mean():+.0f}" if len(b) else "-",
                             f"{b.pnl.min():+.0f}" if len(b) else "-", "✅" if ok else ""])
            # what share of ALL patterns with enough trades were profitable in test (luck check)
            pos_all = np.mean([b.pnl.mean() > 0 for _, _, _, b in scored if len(b) >= 10])
            summary.append([exp_name, side, kept, f"{100 * pos_all:.0f}%"])
            out.append(md(pd.DataFrame(rows, columns=["pattern", "train n", "train won %", "train ₹ avg", "test n",
                                                      "test won %", "test ₹ avg", "test worst ₹", "profitable in test"])))
    out.append("\n## Luck check\n")
    out.append(md(pd.DataFrame(summary, columns=["expiry", "sell", f"top {TOP} still profitable in test",
                                                 "share of ALL patterns profitable in test"])))
    out.append("\nIf the top patterns stay profitable no more often than patterns in general, the ranking found luck, "
               "not a pattern. Past results; not a guarantee.")
    text = "\n".join(out) + "\n"
    (HERE / "results.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
