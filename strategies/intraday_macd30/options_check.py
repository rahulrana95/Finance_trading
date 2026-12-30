"""Test the 30-minute RSI(14) > 70 lead with real Nifty option prices and costs. (T4.43)
RESEARCH ONLY.

Run from the repo root:
    uv run --project backend python strategies/intraday_macd30/options_check.py

Data: data/intraday/cube.npz (strategies/intraday_search/build.py): 1-minute Nifty spot and
nearest-weekly option closes, 2021-05 to 2026-07-02. 30-minute bars start at 09:15 like
TradingView; RSI(14) (Wilder) runs across days.

Signal: a 30-minute bar closes with RSI(14) > 70. Entry at the next minute's option prices
(the first minute of the next bar), ATM strike = spot rounded to 50. No entry at or after 15:15.
Exit after 1, 2 or 4 bars, or at 15:15, whichever is first; never held overnight.

Trades (all bet that Nifty goes up or stays):
  sell ATM put (naked; for comparison only, never allowed)
  bull put spread: sell ATM put, buy the put 200 below
  OTM bull put spread: sell the put 100 below, buy the put 300 below
  buy ATM call
Fills: 1-minute close with slippage max(0.1 pt, 0.5% of price) per leg per side; skip if a
leg's last print is more than 5 minutes old. Charges: brokerage Rs 20 an order, STT,
exchange, SEBI, stamp duty and GST, from backend fintrade.core.charges, for 65 units (1 lot).

Baseline: the same trade entered at EVERY 30-minute bar close, same hold. If the signal is
no better than that, RSI > 70 adds nothing.
Split: 2021-05..2023 and 2024..2026-07. Also expiry day vs other days.
"""

from __future__ import annotations

import datetime as dt
from decimal import Decimal
from pathlib import Path

import numpy as np

from fintrade.core.charges import rates_on

HERE = Path(__file__).resolve().parent
CUBE = HERE.parents[1] / "data" / "intraday" / "cube.npz"
STEP, HALF, EXIT_MIN, MAX_AGE = 50, 50, 360, 5
QTY = 65
SLIP_MIN, SLIP_PCT = 0.1, 0.005
HOLDS = {"1 bar": 1, "2 bars": 2, "4 bars": 4, "to 15:15": 99}
# legs: (type 0=CE 1=PE, strike offset from ATM in points, +1 buy / -1 sell)
TRADES = {
    "sell ATM put (naked)": ((1, 0, -1),),
    "bull put spread ATM/-200": ((1, 0, -1), (1, -200, 1)),
    "OTM bull put spread -100/-300": ((1, -100, -1), (1, -300, 1)),
    "buy ATM call": ((0, 0, 1),),
}


def rsi_signals(spot: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Bar closes (day, bar) and RSI(14) at each, across days."""
    D = spot.shape[0]
    ends = [min(30 * k + 29, 374) for k in range(13)]  # 13 bars: last is 15:15-15:29
    closes = spot[:, ends].reshape(-1).astype(float)
    for i in range(1, len(closes)):  # short sessions (e.g. Muhurat) leave gaps: carry the last close
        if np.isnan(closes[i]):
            closes[i] = closes[i - 1]
    d = np.diff(closes, prepend=closes[0])
    up, dn = np.clip(d, 0, None), np.clip(-d, 0, None)
    a = 1 / 14
    au = np.zeros_like(closes)
    ad = np.zeros_like(closes)
    for i in range(1, len(closes)):
        au[i] = au[i - 1] + a * (up[i] - au[i - 1])
        ad[i] = ad[i - 1] + a * (dn[i] - ad[i - 1])
    rsi = 100 - 100 / (1 + au / np.where(ad == 0, 1e-9, ad))
    return rsi.reshape(D, 13), np.array(ends)


def slip(p: np.ndarray) -> np.ndarray:
    return np.maximum(SLIP_MIN, SLIP_PCT * p)


def trade_rupees(day: dt.date, legs_px0: list[float], legs_px1: list[float], signs: list[int]) -> float:
    r = rates_on(day)
    pct = lambda x: float(x) / 100  # noqa: E731
    pts = 0.0
    cost = 0.0
    for p0, p1, s in zip(legs_px0, legs_px1, signs):
        f0 = p0 + slip(np.array(p0)) * s       # buy pays more, sell gets less
        f1 = p1 - slip(np.array(p1)) * s       # closing: buyer sells, seller buys back
        pts += float(s * (f1 - f0))
        for price, is_sell, is_buy in ((f0, s < 0, s > 0), (f1, s > 0, s < 0)):
            turn = float(price) * QTY
            exch = turn * (pct(r.exchange_pct) + pct(r.sebi_pct) + pct(getattr(r, "ipft_pct", Decimal(0))))
            cost += 20 + 0.18 * (20 + exch) + exch
            if is_sell:
                cost += turn * pct(r.stt_sell_pct)
            if is_buy:
                cost += turn * pct(r.stamp_buy_pct)
    return pts * QTY - cost


def run() -> list[dict]:
    z = np.load(CUBE)
    days, dte, center, spot, opt, age = z["days"], z["dte"], z["center"], z["spot"], z["opt"], z["age"]
    rsi, ends = rsi_signals(spot)
    rows = []
    for di in range(len(days)):
        if di < 5:
            continue  # RSI warm-up
        day = days[di].astype(dt.date)
        for k in range(12):
            m0 = ends[k] + 1
            if m0 >= EXIT_MIN:
                continue
            if np.isnan(spot[di, m0]) or np.isnan(spot[di, EXIT_MIN]):
                continue
            atm = round(float(spot[di, m0]) / STEP) * STEP
            sig = bool(rsi[di, k] > 70)
            for hname, h in HOLDS.items():
                m1 = min(m0 + 30 * h, EXIT_MIN)
                for tname, legs in TRADES.items():
                    p0, p1, ok = [], [], True
                    for typ, off, _ in legs:
                        kk = int(round((atm + off - center[di]) / STEP)) + HALF
                        if not 0 <= kk <= 2 * HALF:
                            ok = False
                            break
                        a, b = opt[di, kk, typ, m0], opt[di, kk, typ, m1]
                        if np.isnan(a) or np.isnan(b) or age[di, kk, typ, m0] > MAX_AGE or a <= 0:
                            ok = False
                            break
                        p0.append(float(a))
                        p1.append(float(b))
                    if not ok:
                        continue
                    rows.append({"day": day, "bar": k, "dte": int(dte[di]), "sig": sig, "hold": hname, "trade": tname,
                                 "rs": trade_rupees(day, p0, p1, [s for *_, s in legs]),
                                 "move": float(spot[di, m1] - spot[di, m0])})
    return rows


def main() -> None:
    import pandas as pd

    df = pd.DataFrame(run())
    df["period"] = np.where(df.day < dt.date(2024, 1, 1), "2021-05..2023", "2024..2026-07")
    df["expiry"] = np.where(df.dte == 0, "expiry day", "other days")
    out = ["# 30-minute RSI(14) > 70 with real Nifty option prices and costs\n",
           f"Rupees per trade for {QTY} units (1 lot), after slippage max({SLIP_MIN} pt, {SLIP_PCT:.1%}) per leg per side "
           "and all charges. 'All bars' = the same trade at every 30-minute bar close (the baseline). "
           "Nearest weekly expiry. Research only; not a guarantee.\n"]

    def block(g: pd.DataFrame) -> list:
        s, b = g[g.sig], g
        return [len(s), f"{100 * (s.rs > 0).mean():.0f}%", f"{s.rs.mean():+,.0f}", f"{s.rs.min():+,.0f}",
                f"{100 * (b.rs > 0).mean():.0f}%", f"{b.rs.mean():+,.0f}", f"{s.rs.mean() - b.rs.mean():+,.0f}"]

    hdr = ["trade", "hold", "signals", "win %", "avg Rs", "worst Rs", "all bars win %", "all bars avg Rs", "signal minus all bars"]
    for (period, ex), part in [((p, None), df[df.period == p]) for p in sorted(df.period.unique())] + \
                               [(("2021-05..2026-07", e), df[df.expiry == e]) for e in ("expiry day", "other days")]:
        out.append(f"\n## {period}{' — ' + ex if ex else ''}\n")
        out.append("| " + " | ".join(hdr) + " |\n|" + "---|" * len(hdr))
        for (t, h), g in part.groupby(["trade", "hold"], sort=False):
            out.append("| " + " | ".join(map(str, [t, h] + block(g))) + " |")
    # yearly for the most plausible version
    for title, g in (("all days", df), ("expiry day only", df[df.dte == 0])):
        out.append(f"\n## By year: bull put spread ATM/-200, hold 4 bars, signal only, {title}\n")
        g = g[(g.trade == "bull put spread ATM/-200") & (g.hold == "4 bars") & g.sig]
        yr = g.groupby(g.day.map(lambda d: d.year)).rs.agg(["count", "sum", "mean", "min"])
        out.append("| year | trades | total Rs | avg Rs | worst Rs |\n|---|---|---|---|---|")
        out += [f"| {y} | {int(r['count'])} | {r['sum']:+,.0f} | {r['mean']:+,.0f} | {r['min']:+,.0f} |" for y, r in yr.iterrows()]
    text = "\n".join(out) + "\n"
    (HERE / "options_results.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
