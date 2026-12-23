"""Estimate the support-break bull put spread on 2008-2018, before the option data (T4.37).
No option prices exist here, so the short strike is placed where a 0.12-delta put would be,
using India VIX as the volatility (x1.15 for the put skew), 7 calendar days to expiry. A trade
"crosses" when Nifty closes below that strike 4 trading days later (the day-before-expiry exit).
Run: python3 early.py"""

import math
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
N = lambda x: 0.5 * (1 + math.erf(x / math.sqrt(2)))  # noqa: E731


def strike_for(spot: float, vol: float, t: float, target: float = 0.12) -> float:
    lo, hi = spot * 0.7, spot
    for _ in range(60):
        k = (lo + hi) / 2
        d1 = (math.log(spot / k) + (0.065 + vol * vol / 2) * t) / (vol * math.sqrt(t))
        if N(-d1) > target:
            hi = k
        else:
            lo = k
    return (lo + hi) / 2


def main() -> None:
    df = pd.read_csv(HERE / "data" / "nifty.csv", parse_dates=["day"], index_col="day")
    vix = pd.read_csv(HERE / "data" / "vix.csv", parse_dates=["day"], index_col="day").close
    df = df[(df.index >= "2008-06-01") & (df.index < pd.Timestamp.today().normalize())]
    c = df.close
    lo = df.low.shift().rolling(20).min()
    dn = c < lo
    dn &= ~dn.shift().rolling(10).max().fillna(0).astype(bool)
    rows = []
    for d in df.index[dn]:
        i = df.index.get_loc(d)
        if i + 4 >= len(df) or d not in vix.index:
            continue
        k = strike_for(c.iloc[i], vix[d] / 100 * 1.15, 7 / 365)
        exit_close = c.iloc[i + 4]
        rows.append({"day": d.date(), "close": round(c.iloc[i]), "vix": vix[d], "strike_dist%": round(100 * (1 - k / c.iloc[i]), 1),
                     "exit_vs_strike%": round(100 * (exit_close / k - 1), 1), "crossed": exit_close < k})
    r = pd.DataFrame(rows)
    for name, part in (("2008–2018", r[r.day < pd.Timestamp("2019-01-01").date()]), ("2019–2026", r[r.day >= pd.Timestamp("2019-01-01").date()])):
        print(f"{name}: {len(part)} support breaks, short strike crossed at exit in {int(part.crossed.sum())}")
    print(r[r.crossed].to_string(index=False))


if __name__ == "__main__":
    main()
