"""30-minute MACD flips, sold with a hedge: when to enter and when not. (T4.44) RESEARCH ONLY.

Run from the repo root:
    uv run --project backend python strategies/intraday_macd30/macd_filters.py

Base signal: the 30-minute MACD(12,26,9) histogram turns green -> sell a bull put spread;
turns red -> sell a bear call spread. Hedged only:
  ATM:  sell the ATM option, buy the one 200 points further out
  OTM:  sell 100 points out, buy 300 points out
Entry at the next minute after the bar closes; no entry at or after 15:15. Exits:
  peak     first 30-minute close where the histogram shrinks (owner's idea), or 15:15
  4 bars   2 hours, or 15:15
  15:15    same-day close
Prices: real 1-minute nearest-weekly option closes (data/intraday/cube.npz, 2021-05..2026-07),
slippage max(0.1 pt, 0.5%) per leg per side, all charges, 65 units. Same machinery as
options_check.py.

Filters (known at the signal bar's close; daily ones use the PREVIOUS day's close):
30-minute MACD line above/below 0, histogram flip size, EMA 9 vs 21, RSI(14) zones, time of day,
expiry day, Nifty daily trend (close vs 20-day and 200-day average, daily MACD histogram), India
VIX level, gap and the day's move so far.

Method: each filter is scored on 2021-05..2023 (train) and checked on 2024..2026-07 (test) by the
change in average rupees per trade versus all flips. A filter counts only if it helps (or hurts)
in BOTH periods with at least 25 trades in each. The best pair of filters picked on train is
checked on test. Research only; not a guarantee.
"""

from __future__ import annotations

import datetime as dt
import itertools
from pathlib import Path

import numpy as np
import pandas as pd

import options_check as O

HERE = Path(__file__).resolve().parent
DAILY = HERE.parents[0] / "nifty50_9_21_ema_cross_spread_cross_pilot" / "data"
SPREADS = {"ATM/200": (0, 200), "OTM 100/300": (100, 300)}
EXITS = ("peak", "4 bars", "15:15")
MIN_N = 25


def ema(x: np.ndarray, span: int) -> np.ndarray:
    a, out = 2 / (span + 1), np.empty_like(x)
    out[0] = x[0]
    for i in range(1, len(x)):
        out[i] = out[i - 1] + a * (x[i] - out[i - 1])
    return out


def daily_features(days: np.ndarray) -> pd.DataFrame:
    n = pd.read_csv(DAILY / "nifty50_daily.csv", parse_dates=["day"]).set_index("day").sort_index()
    v = pd.read_csv(DAILY / "india_vix_daily.csv", parse_dates=["day"]).set_index("day").close.rename("vix")
    c = n.close
    line = c.ewm(span=12, adjust=False).mean() - c.ewm(span=26, adjust=False).mean()
    f = pd.DataFrame({
        "above20": c > c.rolling(20).mean(), "above200": c > c.rolling(200).mean(),
        "dmacd_green": (line - line.ewm(span=9, adjust=False).mean()) > 0,
        "vix": v.reindex(c.index).ffill(), "close": c,
    }).shift(1)  # yesterday's values only
    return f.reindex(pd.to_datetime(days.astype(str))).reset_index(drop=True)


def build() -> pd.DataFrame:
    z = np.load(O.CUBE)
    days, dte, center, spot, opt, age = z["days"], z["dte"], z["center"], z["spot"], z["opt"], z["age"]
    D = len(days)
    ends = np.array([min(30 * k + 29, 374) for k in range(13)])
    c = spot[:, ends].reshape(-1).astype(float)
    for i in range(1, len(c)):
        if np.isnan(c[i]):
            c[i] = c[i - 1]
    line = ema(c, 12) - ema(c, 26)
    hist = line - ema(line, 9)
    e9, e21 = ema(c, 9), ema(c, 21)
    rsi, _ = O.rsi_signals(spot)
    rsi = rsi.reshape(-1)
    H = hist.reshape(D, 13)
    daily = daily_features(days)
    rows = []
    for di in range(10, D):
        day = days[di].astype(dt.date)
        dd = daily.iloc[di]
        if np.isnan(spot[di, O.EXIT_MIN]):
            continue
        open_ = spot[di, 0]
        for k in range(12):
            i = di * 13 + k
            green, red = hist[i] > 0 >= hist[i - 1], hist[i] < 0 <= hist[i - 1]
            if not (green or red):
                continue
            m0 = ends[k] + 1
            if m0 >= O.EXIT_MIN or np.isnan(spot[di, m0]):
                continue
            side = 1 if green else -1
            # exits
            kp = k + 1
            while kp < 12 and side * H[di, kp] >= side * H[di, kp - 1] and side * H[di, kp] > 0:
                kp += 1
            exits = {"peak": min(ends[kp] + 1, O.EXIT_MIN) if kp < 12 else O.EXIT_MIN,
                     "4 bars": min(m0 + 120, O.EXIT_MIN), "15:15": O.EXIT_MIN}
            atm = round(float(spot[di, m0]) / O.STEP) * O.STEP
            typ = 1 if green else 0  # PE for bull put, CE for bear call
            prev_close = dd.close
            feats = {
                "MACD line above 0": line[i] > 0, "MACD line below 0": line[i] < 0,
                "big flip (|hist| > 2x median)": None,  # filled below
                "EMA 9 above 21": e9[i] > e21[i], "EMA 9 below 21": e9[i] < e21[i],
                "RSI > 60": rsi[i] > 60, "RSI < 40": rsi[i] < 40, "RSI 40-60": 40 <= rsi[i] <= 60,
                "before 11:15": k <= 3, "11:15-13:15": 4 <= k <= 7, "after 13:15": k >= 8,
                "expiry day": dte[di] == 0, "1 day to expiry": dte[di] == 1, "2+ days to expiry": dte[di] >= 2,
                "Nifty above 20-day avg": bool(dd.above20), "Nifty below 20-day avg": not bool(dd.above20),
                "Nifty above 200-day avg": bool(dd.above200), "Nifty below 200-day avg": not bool(dd.above200),
                "daily MACD green": bool(dd.dmacd_green), "daily MACD red": not bool(dd.dmacd_green),
                "VIX < 13": dd.vix < 13, "VIX 13-17": 13 <= dd.vix < 17, "VIX >= 17": dd.vix >= 17,
                "gap up > 0.3%": open_ / prev_close - 1 > 0.003, "gap down > 0.3%": open_ / prev_close - 1 < -0.003,
                "day up > 0.5% so far": c[i] / prev_close - 1 > 0.005, "day down > 0.5% so far": c[i] / prev_close - 1 < -0.005,
            }
            for sname, (near, far) in SPREADS.items():
                legs = ((typ, -side * near, -1), (typ, -side * far, 1))  # sell near, buy far
                for ename, m1 in exits.items():
                    p0, p1, ok = [], [], True
                    for t, off, _ in legs:
                        kk = int(round((atm + off - center[di]) / O.STEP)) + O.HALF
                        if not 0 <= kk <= 2 * O.HALF:
                            ok = False
                            break
                        a, b = opt[di, kk, t, m0], opt[di, kk, t, m1]
                        if np.isnan(a) or np.isnan(b) or a <= 0 or age[di, kk, t, m0] > O.MAX_AGE:
                            ok = False
                            break
                        p0.append(float(a))
                        p1.append(float(b))
                    if not ok:
                        continue
                    rs = O.trade_rupees(day, p0, p1, [s for *_, s in legs])
                    rows.append({"day": day, "dir": "green → bull put spread" if green else "red → bear call spread",
                                 "spread": sname, "exit": ename, "rs": rs, "absh": abs(hist[i]), **feats})
    df = pd.DataFrame(rows)
    med = df.groupby("dir").absh.transform("median")
    df["big flip (|hist| > 2x median)"] = df.absh > 2 * med
    df["period"] = np.where(df.day < dt.date(2024, 1, 1), "train", "test")
    return df


def main() -> None:
    df = build()
    filters = [c for c in df.columns if c not in ("day", "dir", "spread", "exit", "rs", "absh", "period")]
    out = ["# 30-minute MACD flips sold with a hedge: when to enter, when not\n",
           "Rupees per trade, 1 lot (65), real 1-minute option prices, slippage and all charges. "
           "Train 2021-05..2023, test 2024..2026-07. Research only; not a guarantee.\n",
           "\n## 1. All flips, no filter\n",
           "| signal | spread | exit | train trades | train avg Rs | train win % | test trades | test avg Rs | test win % | test worst Rs |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for (d, s, e), g in df.groupby(["dir", "spread", "exit"]):
        tr, te = g[g.period == "train"], g[g.period == "test"]
        out.append(f"| {d} | {s} | {e} | {len(tr)} | {tr.rs.mean():+,.0f} | {100 * (tr.rs > 0).mean():.0f}% | {len(te)} | "
                   f"{te.rs.mean():+,.0f} | {100 * (te.rs > 0).mean():.0f}% | {te.rs.min():+,.0f} |")
    enter, avoid, pairs = [], [], []
    luck = []
    for (d, s, e), g in df.groupby(["dir", "spread", "exit"]):
        tr, te = g[g.period == "train"], g[g.period == "test"]
        for f in filters:
            a, b = tr[tr[f].astype(bool)], te[te[f].astype(bool)]
            if len(a) < MIN_N or len(b) < MIN_N:
                continue
            da, db = a.rs.mean() - tr.rs.mean(), b.rs.mean() - te.rs.mean()
            luck.append((da > 0) == (db > 0))
            row = [d, s, e, f, len(a), f"{a.rs.mean():+,.0f}", f"{da:+,.0f}", len(b), f"{b.rs.mean():+,.0f}", f"{db:+,.0f}",
                   f"{100 * (b.rs > 0).mean():.0f}%"]
            if da > 0 and db > 0:
                enter.append((db, row, b.rs.mean()))
            elif da < 0 and db < 0:
                avoid.append((db, row))
        # best pair on train
        best = None
        for f1, f2 in itertools.combinations(filters, 2):
            m = tr[f1].astype(bool) & tr[f2].astype(bool)
            if m.sum() >= MIN_N and (best is None or tr[m].rs.mean() > best[0]):
                best = (tr[m].rs.mean(), f1, f2, int(m.sum()))
        if best:
            m = te[best[1]].astype(bool) & te[best[2]].astype(bool)
            pairs.append([d, s, e, f"{best[1]} + {best[2]}", best[3], f"{best[0]:+,.0f}", int(m.sum()),
                          f"{te[m].rs.mean():+,.0f}" if m.sum() else "-", f"{te[m].rs.sum():+,.0f}" if m.sum() else "-"])
    hdr = "| signal | spread | exit | filter | train n | train avg Rs | vs all (train) | test n | test avg Rs | vs all (test) | test win % |\n|" + "---|" * 11
    out.append(f"\n## 2. ENTER only when (helped in both periods) — sorted by test gain\n\n{hdr}")
    out += ["| " + " | ".join(map(str, r)) + " |" for _, r, _ in sorted(enter, key=lambda x: -x[0])[:30]]
    prof = [r for _, r, m in enter if m > 0]
    out.append(f"\nOf these, {len(prof)} have a POSITIVE test average after costs.")
    out.append(f"\n## 3. DO NOT enter when (hurt in both periods) — worst first\n\n{hdr}")
    out += ["| " + " | ".join(map(str, r)) + " |" for _, r in sorted(avoid, key=lambda x: x[0])[:30]]
    out.append(f"\nLuck check: a filter's direction (helps/hurts) repeated from train to test in "
               f"{100 * np.mean(luck):.0f}% of {len(luck)} cases (50% = coin flip).\n")
    out.append("\n## 4. Best pair of filters picked on train, checked on test\n")
    out.append("| signal | spread | exit | filters | train n | train avg Rs | test n | test avg Rs | test total Rs |\n|" + "---|" * 9)
    out += ["| " + " | ".join(map(str, r)) + " |" for r in pairs]
    text = "\n".join(out) + "\n"
    (HERE / "macd_filters_results.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
