"""Check the one theme that survived search.py: 30-minute RSI(14) > 70 -> bet UP (and the
mirror, RSI(14) < 30 -> bet DOWN), without the weekday filter. (T4.42)
Run from the repo root: uv run --with pyarrow --with pandas python strategies/intraday_macd30/rsi_check.py"""

import numpy as np
import pandas as pd

import search as Q
import study as S


def main() -> str:
    mins, yh = S.from_minutes(), S.from_yahoo()
    rows = []
    for label, df, lo, hi in (("2021-05..2023", mins, None, Q.TRAIN_END), ("2024..2026-07", mins, Q.TRAIN_END, Q.TEST_END),
                              ("2026-10..12 (Yahoo)", yh, None, None)):
        F, moves, bar, _ = Q.features(df)
        t = df.index
        m = np.ones(len(df), dtype=bool)
        if lo:
            m &= np.asarray(t >= pd.Timestamp(lo, tz=S.IST))
        if hi:
            m &= np.asarray(t < pd.Timestamp(hi, tz=S.IST))
        cols, sc = Q.score(F, moves, bar, m)
        for cname, side in (("RSI(14) > 70", 1), ("RSI(14) < 30", -1)):
            i = cols.index(cname)
            for j, hname in enumerate(Q.HOLDS):
                v = sc.get(((i,), side, j))
                if v:
                    rows.append([cname + (" → bet UP" if side > 0 else " → bet DOWN"), hname, label, v[0],
                                 f"{100 * v[1]:.0f}%", f"{100 * v[2]:.0f}%", f"{v[3]:+.1f}", f"{v[4]:+.1f}"])
    cols = ["rule", "hold", "period", "signals", "WIN %", "random WIN %", "avg pts", "random avg pts"]
    return "\n".join(["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows])


if __name__ == "__main__":
    text = main()
    (Q.HERE / "rsi_check.md").write_text("# 30-minute RSI(14) extremes, no weekday filter\n\n" + text + "\n\nIndex points only. Research only; not a guarantee.\n")
    print(text)
