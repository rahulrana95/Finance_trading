"""Yearly return of simple rules on one stock vs just holding it. Usage: python3 cagr.py ICICIBANK

Decision at day t's close, position from t+1's open (open-to-open returns), 0.125% cost per
side on every change. Rules are standard textbook settings, not tuned on this stock.
Short rules (sell then buy back) are shown for comparison only: in India an overnight short
in a stock needs futures, which AGENTS.md does not allow for stocks.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
SYM = sys.argv[1] if len(sys.argv) > 1 else "ICICIBANK"
SIDE_COST = 0.00125

d = pd.read_csv(ROOT / "data/stocks/ohlc" / f"{SYM}.csv", parse_dates=["day"], index_col="day")
n = pd.read_csv(ROOT / "data/stocks/ohlc/_NSEI.csv", parse_dates=["day"], index_col="day")["close"]
n = n.reindex(d.index).ffill()
c, o = d.close, d.open
e = lambda k: c.ewm(span=k, adjust=False).mean()  # noqa: E731
s200, nifty_up = c.rolling(200).mean(), n > n.rolling(200).mean()
mid, sd = c.rolling(20).mean(), c.rolling(20).std()
dd = c.diff()
up = dd.clip(lower=0).ewm(alpha=0.5, adjust=False).mean()
dn = (-dd.clip(upper=0)).ewm(alpha=0.5, adjust=False).mean()
rsi2 = 100 - 100 / (1 + up / dn)


def hold_for(entry: pd.Series, days: int) -> pd.Series:
    pos, left = [], 0
    for on in entry.to_numpy():
        left = days if on else max(left - 1, 0)
        pos.append(1.0 if left else 0.0)
    return pd.Series(pos, index=entry.index)


def until(entry: pd.Series, leave: pd.Series) -> pd.Series:
    pos, inside = [], False
    for a, b in zip(entry.to_numpy(), leave.to_numpy(), strict=True):
        inside = (inside or a) and not (inside and b)
        pos.append(1.0 if inside else 0.0)
    return pd.Series(pos, index=entry.index)


RULES = {
    "Buy and hold": pd.Series(1.0, index=c.index),
    "Hold while above 200-day average": (c > s200).astype(float),
    "Hold while 9 EMA above 21 EMA": (e(9) > e(21)).astype(float),
    "Hold while above 50 EMA": (c > e(50)).astype(float),
    "Lower Bollinger dip (Nifty up), hold 20 days": hold_for((c < mid - 2 * sd) & nifty_up, 20),
    "RSI(2) < 10 above 200-day, sell above 5-day avg": until(
        (rsi2 < 10) & (c > s200), c > c.rolling(5).mean()),
    "Dip rule + hold while above 200-day": np.maximum(
        (c > s200).astype(float), hold_for((c < mid - 2 * sd) & nifty_up, 20)),
    "SHORT while below 200-day (sell, buy back)": -(c < s200).astype(float),
    "SHORT when 9 EMA below 21 EMA": -(e(9) < e(21)).astype(float),
}


def stats(pos: pd.Series, start: str, end: str) -> dict[str, float]:
    r = o.shift(-1) / o - 1  # open t -> open t+1
    p = pos.shift(1).fillna(0)  # decided at t-1 close, held from t open
    net = p * r - p.diff().abs().fillna(0) * SIDE_COST
    net = net[start:end].dropna()
    eq = (1 + net).cumprod()
    yrs = len(net) / 252
    yearly = (1 + net).groupby(net.index.year).prod() - 1
    return {
        "CAGR%": 100 * (eq.iloc[-1] ** (1 / yrs) - 1),
        "worst fall%": 100 * (eq / eq.cummax() - 1).min(),
        "worst year%": 100 * yearly.min(),
        "years up": f"{(yearly > 0).sum()}/{len(yearly)}",
        "time in market%": 100 * p[start:end].abs().mean(),
        "trades": int((p[start:end].diff().abs() > 0).sum() // 2),
    }


for label, (a, b) in {"2015-2026 (12 years)": ("2015", "2026"), "2022-2026 only": ("2022", "2026")}.items():
    print(f"\n## {SYM} {label}")
    print(pd.DataFrame({k: stats(v, a, b) for k, v in RULES.items()}).T.to_markdown(floatfmt=".1f"))
