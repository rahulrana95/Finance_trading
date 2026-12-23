"""Which technical patterns predict one stock (default ICICIBANK)? An honest search.

Signal at day t's close, buy at the next open. Two ways to score:
- direction: is the close N days later above the entry? (N = 1, 3, 5, 10, 20)
- trade: target and stop in ATR multiples, at most 20 days; win = closed above entry.
Costs 0.25% a round trip. Train 2015-2021, test 2022-2026. Every rule is also compared
with "buy any day" (the base rate), because a stock that rose 5x is up on most days.

Usage: python3 search.py [SYMBOL]
"""

import sys
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
SYM = sys.argv[1] if len(sys.argv) > 1 else "ICICIBANK"
COST = 0.0025
SPLIT = pd.Timestamp("2022-01-01")
START = pd.Timestamp("2015-01-01")


def load():
    d = pd.read_csv(ROOT / "data/stocks/ohlc" / f"{SYM}.csv", parse_dates=["day"], index_col="day")
    n = pd.read_csv(ROOT / "data/stocks/ohlc/_NSEI.csv", parse_dates=["day"], index_col="day")["close"]
    return d, n.reindex(d.index).ffill()


def rules(d: pd.DataFrame, nifty: pd.Series) -> dict[str, pd.Series]:
    o, h, l, c = d.open, d.high, d.low, d.close
    e = lambda n: c.ewm(span=n, adjust=False).mean()  # noqa: E731
    e9, e21, e50 = e(9), e(21), e(50)
    s200 = c.rolling(200).mean()
    body, rng = (c - o).abs(), (h - l)
    lower = np.minimum(o, c) - l
    upper = h - np.maximum(o, c)
    pc, po = c.shift(1), o.shift(1)

    def rsi(n):
        dd = c.diff()
        up = dd.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
        dn = (-dd.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
        return 100 - 100 / (1 + up / dn)

    r2, r14 = rsi(2), rsi(14)
    macd = e(12) - e(26)
    sig = macd.ewm(span=9, adjust=False).mean()
    mid, sd = c.rolling(20).mean(), c.rolling(20).std()
    tr = pd.concat([rng, (h - pc).abs(), (l - pc).abs()], axis=1).max(axis=1)
    atr10 = tr.ewm(alpha=0.1, adjust=False).mean()
    st_line = (h + l) / 2 - 3 * atr10  # simple supertrend-style floor
    x = lambda a, b: (a > b) & (a.shift(1) <= b.shift(1))  # noqa: E731
    base = {
        "close crosses above 9 EMA": x(c, e9),
        "9 EMA crosses above 21 EMA": x(e9, e21),
        "9 EMA crosses above 50 EMA": x(e9, e50),
        "close above rising 9 EMA after dip below it": (c > e9) & (e9 > e9.shift(1)) & (l < e9),
        "20-day breakout": c > h.rolling(20).max().shift(1),
        "55-day breakout": c > h.rolling(55).max().shift(1),
        "52-week high": c > c.rolling(252).max().shift(1),
        "inside bar breakout": (h.shift(1) < h.shift(2)) & (l.shift(1) > l.shift(2)) & (c > h.shift(1)),
        "bullish engulfing": (pc < po) & (c > o) & (c >= po) & (o <= pc),
        "hammer": (lower > 2 * body) & (upper < body + 1e-9) & (rng > 0) & (c < c.rolling(10).mean()),
        "doji after 3 down days": (body < 0.1 * rng) & (pc < c.shift(2)) & (c.shift(2) < c.shift(3)),
        "three white soldiers": (c > o) & (pc > po) & (c.shift(2) > o.shift(2)) & (c > pc) & (pc > c.shift(2)),
        "bullish marubozu": (c > o) & (body > 0.9 * rng) & (rng > rng.rolling(20).mean()),
        "gap up": o > h.shift(1),
        "gap down then green": (o < l.shift(1)) & (c > o),
        "RSI(2) below 10": r2 < 10,
        "RSI(14) below 30": r14 < 30,
        "RSI(14) crosses above 50": x(r14, pd.Series(50, index=c.index)),
        "MACD crosses signal": x(macd, sig),
        "MACD crosses zero": x(macd, pd.Series(0, index=c.index)),
        "touch lower Bollinger band": l < mid - 2 * sd,
        "close above upper Bollinger band": c > mid + 2 * sd,
        "supertrend-style flip up": x(c, st_line.rolling(10).max()),
        "3 down closes": (c < pc) & (pc < c.shift(2)) & (c.shift(2) < c.shift(3)),
        "down 3% in a day": c / pc - 1 < -0.03,
        "any day (base rate)": pd.Series(True, index=c.index),
    }
    filters = {
        "": pd.Series(True, index=c.index),
        " | above 200 SMA": c > s200,
        " | Nifty above 200 SMA": nifty > nifty.rolling(200).mean(),
    }
    return {k + f: (s & m).fillna(False) for (k, s), (f, m) in product(base.items(), filters.items())}


def score(d: pd.DataFrame, sig: pd.Series) -> list[dict]:
    O, H, L, C = (d[k].to_numpy() for k in ("open", "high", "low", "close"))
    pc = np.roll(C, 1)
    tr = np.maximum(H - L, np.maximum(abs(H - pc), abs(L - pc)))
    A = pd.Series(tr).ewm(alpha=1 / 14, adjust=False).mean().to_numpy()
    days = d.index
    t = np.nonzero(sig.to_numpy() & (days >= START))[0]
    t = t[t + 21 < len(C)]
    if len(t) == 0:
        return []
    test = days[t] >= SPLIT
    entry = O[t + 1]
    out = []
    for n in (1, 3, 5, 10, 20):
        ret = C[t + n] / entry - 1 - COST
        out.append(("direction", f"up after {n}d", ret, test))
    for tgt, stp in ((0.5, 3), (1, 1), (1, 2), (2, 1), (2, 2), (3, 1.5)):
        target, stop = entry + tgt * A[t], entry - stp * A[t]
        idx = t[:, None] + 1 + np.arange(20)[None, :]
        hs, ht = L[idx] <= stop[:, None], H[idx] >= target[:, None]
        fs = np.where(hs.any(1), hs.argmax(1), 99)
        ft = np.where(ht.any(1), ht.argmax(1), 99)
        px = np.where(fs <= ft, np.where(fs < 99, stop, C[t + 20]), target)
        ret = px / entry - 1 - COST
        out.append(("trade", f"target {tgt} ATR / stop {stp} ATR", ret, test))
    rows = []
    for kind, exit_, ret, is_test in out:
        for half, mask in (("train", ~is_test), ("test", is_test)):
            r = ret[mask]
            rows.append({"kind": kind, "exit": exit_, "half": half, "n": len(r),
                         "win%": 100 * (r > 0).mean() if len(r) else np.nan,
                         "avg%": 100 * r.mean() if len(r) else np.nan})
    return rows


def main() -> None:
    d, nifty = load()
    rows = []
    for name, s in rules(d, nifty).items():
        for r in score(d, s):
            rows.append({"rule": name, **r})
    df = pd.DataFrame(rows)
    w = df.pivot_table(index=["rule", "kind", "exit"], columns="half", values=["n", "win%", "avg%"])
    w.columns = [f"{a}_{b}" for a, b in w.columns]
    w = w.reset_index()
    w = w[(w.n_train >= 20) & (w.n_test >= 10)]
    base = w[w.rule == "any day (base rate)"].set_index(["kind", "exit"])
    w = w.join(base[["win%_train", "win%_test"]].add_prefix("base_"), on=["kind", "exit"])
    w.to_csv(Path(__file__).parent / f"{SYM}_all.csv", index=False, float_format="%.2f")
    cols = ["rule", "exit", "n_train", "win%_train", "avg%_train", "n_test", "win%_test", "avg%_test",
            "base_win%_test"]
    f = lambda x: x[cols].to_markdown(index=False, floatfmt=".1f")  # noqa: E731
    print(f"{SYM}: {len(w)} rule+exit combinations tested\n")
    print("## Highest win rate in TRAINING, and what happened in TEST")
    print(f(w.sort_values("win%_train", ascending=False).head(15)))
    print("\n## Highest win rate in TEST (hindsight; for reference only)")
    print(f(w.sort_values("win%_test", ascending=False).head(10)))
    print("\n## Best average return in training that stayed positive and beat base in test")
    ok = w[(w["avg%_train"] > 0) & (w["avg%_test"] > 0) & (w["win%_test"] > w["base_win%_test"])
           & (w["win%_train"] > w["base_win%_train"]) & (w.n_test >= 20)]
    print(f(ok.sort_values("avg%_train", ascending=False).head(15)))
    print("\n## Base rate (buy any day)")
    print(f(w[w.rule == "any day (base rate)"]))
    hi = w[(w["win%_train"] >= 90) | (w["win%_test"] >= 90)]
    print(f"\ncombinations at >=90% in train: {(w['win%_train'] >= 90).sum()}, in test: "
          f"{(w['win%_test'] >= 90).sum()}, in both: {((w['win%_train'] >= 90) & (w['win%_test'] >= 90)).sum()}")
    print(f(hi.head(10)) if len(hi) else "")


if __name__ == "__main__":
    main()
