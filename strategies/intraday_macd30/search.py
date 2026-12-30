"""Search for a 30-minute Nifty rule that beats random timing (T4.42). RESEARCH ONLY.

Run from the repo root:
    uv run --with pyarrow --with pandas python strategies/intraday_macd30/search.py

Rules: 36 conditions known at a 30-minute bar's close (MACD, EMA 9/21, RSI, EMA 21/200 position,
time of day, gap, opening-range break, previous-day high/low break, streaks, big bars, the day's
move so far, weekday), alone and in pairs, x bet up / bet down, x hold 1, 2, 4, 8 bars or to the
close (always exits the same day). Entry at the signal bar's close.

Two scores, both compared with random timing at the SAME time of day and hold:
  seller:  WIN if the index ends no more than 20 points against the bet (owner's rule)
  buyer:   average move in the bet's direction, in points
Picked on 2021-05..2023 (train, at least 80 signals), checked on 2024..2026-07 (test) and on
Yahoo 30-minute bars 2026-10..12 (fresh). A luck check compares the top picks with all rules.
Index points only: no option prices, no costs.
"""

from __future__ import annotations

import itertools
from pathlib import Path

import numpy as np
import pandas as pd

import study as S

HERE = Path(__file__).resolve().parent
BAND = 20.0
HOLDS = {"1 bar": 1, "2 bars": 2, "4 bars": 4, "8 bars": 8, "to close": 99}
TRAIN_END, TEST_END = "2024-01-01", "2026-07-03"
MIN_N = 80
TOP = 15


def features(df: pd.DataFrame) -> tuple[pd.DataFrame, np.ndarray, np.ndarray, np.ndarray]:
    c, h, lo, o = df.close, df.high, df.low, df.open
    day = df.index.date
    bar = df.groupby(day).cumcount().values
    last = df.groupby(day).cumcount(ascending=False).values == 0
    line, hist = S.macd(c)
    e9, e21, e200 = (c.ewm(span=s, adjust=False).mean() for s in (9, 21, 200))
    d = c.diff()
    rsi = lambda k: 100 - 100 / (1 + d.clip(lower=0).ewm(alpha=1 / k, adjust=False).mean()  # noqa: E731
                                 / (-d.clip(upper=0)).ewm(alpha=1 / k, adjust=False).mean())
    r14, r2 = rsi(14), rsi(2)
    days = pd.Series(day, index=df.index)
    prev_close = c.groupby(day).last().shift().reindex(day).values
    prev_high = h.groupby(day).max().shift().reindex(day).values
    prev_low = lo.groupby(day).min().shift().reindex(day).values
    first_open = o.groupby(day).first().reindex(day).values
    or_high = h.groupby(day).first().reindex(day).values
    or_low = lo.groupby(day).first().reindex(day).values
    day_move = c.values / prev_close - 1
    gap = first_open / prev_close - 1
    rng = (h - lo)
    avg_rng = rng.rolling(50).mean()
    up_bar, dn_bar = (c > o).astype(int), (c < o).astype(int)
    streak = lambda s: s.groupby((s != s.shift()).cumsum()).cumsum() * s  # noqa: E731
    first_cross = lambda cond: cond & ~cond.groupby(days).cummax().shift().fillna(False).astype(bool).values  # noqa: E731
    above_or = pd.Series(c.values > or_high, index=df.index) & (bar > 0)
    below_or = pd.Series(c.values < or_low, index=df.index) & (bar > 0)
    wd = pd.Series(df.index.weekday, index=df.index)
    f = {
        "MACD hist turns green": (hist > 0) & (hist.shift() <= 0), "MACD hist turns red": (hist < 0) & (hist.shift() >= 0),
        "MACD crosses above 0": (line > 0) & (line.shift() <= 0), "MACD crosses below 0": (line < 0) & (line.shift() >= 0),
        "EMA 9 crosses above 21": (e9 > e21) & (e9.shift() <= e21.shift()), "EMA 9 crosses below 21": (e9 < e21) & (e9.shift() >= e21.shift()),
        "RSI(14) < 30": r14 < 30, "RSI(14) > 70": r14 > 70, "RSI(2) < 10": r2 < 10, "RSI(2) > 90": r2 > 90,
        "close > EMA 21": c > e21, "close < EMA 21": c < e21, "close > EMA 200": c > e200, "close < EMA 200": c < e200,
        "first bar (09:15)": pd.Series(bar == 0, index=df.index), "morning (09:45-11:15)": pd.Series((bar >= 1) & (bar <= 4), index=df.index),
        "midday (11:45-13:45)": pd.Series((bar >= 5) & (bar <= 9), index=df.index), "last hour (14:15+)": pd.Series(bar >= 10, index=df.index),
        "gap up > 0.3%": pd.Series(gap > 0.003, index=df.index), "gap down > 0.3%": pd.Series(gap < -0.003, index=df.index),
        "breaks opening-range high (first time)": first_cross(above_or), "breaks opening-range low (first time)": first_cross(below_or),
        "breaks previous-day high (first time)": first_cross(pd.Series(c.values > prev_high, index=df.index)),
        "breaks previous-day low (first time)": first_cross(pd.Series(c.values < prev_low, index=df.index)),
        "3 up bars in a row": streak(up_bar) >= 3, "3 down bars in a row": streak(dn_bar) >= 3,
        "big up bar (2x range)": (rng > 2 * avg_rng) & (c > o), "big down bar (2x range)": (rng > 2 * avg_rng) & (c < o),
        "day up > 0.5% so far": pd.Series(day_move > 0.005, index=df.index), "day down > 0.5% so far": pd.Series(day_move < -0.005, index=df.index),
        "day flat (±0.2%)": pd.Series(np.abs(day_move) < 0.002, index=df.index),
        "Monday": wd == 0, "Tuesday": wd == 1, "Wednesday": wd == 2, "Thursday": wd == 3, "Friday": wd == 4,
    }
    F = pd.DataFrame(f).fillna(False).astype(bool)
    F[~last] = F[~last]  # entries on the last bar have no exit that day; masked below
    F.loc[last] = False
    F.iloc[:250] = False  # warm-up
    # exits: for each hold, the move from bar t close to bar min(t+h, last bar of day) close
    cv = c.values
    end_idx = np.array(pd.Series(np.arange(len(df))).groupby(day).transform("max"))
    moves = np.zeros((len(HOLDS), len(df)))
    for j, hh in enumerate(HOLDS.values()):
        k = np.minimum(np.arange(len(df)) + hh, end_idx)
        moves[j] = cv[k] - cv
    return F, moves, bar, np.array(day)


def score(F, moves, bar, mask):
    """Per rule (conditions, direction, hold): n, win %, baseline win %, avg move, baseline move."""
    cols = list(F.columns)
    X = F.values & mask[:, None]
    # baselines by time of day, per hold and direction
    base_win, base_mv = {}, {}
    for j in range(len(HOLDS)):
        for side in (1, -1):
            mv = side * moves[j]
            bw = np.zeros(14)
            bm = np.zeros(14)
            for b in range(14):
                sel = mask & (bar == b)
                if sel.any():
                    bw[b] = (mv[sel] >= -BAND).mean()
                    bm[b] = mv[sel].mean()
            base_win[j, side], base_mv[j, side] = bw, bm
    out = {}
    for cmb in [(a,) for a in range(len(cols))] + list(itertools.combinations(range(len(cols)), 2)):
        sel = X[:, cmb[0]] if len(cmb) == 1 else X[:, cmb[0]] & X[:, cmb[1]]
        idx = np.flatnonzero(sel)
        if len(idx) == 0:
            continue
        for j in range(len(HOLDS)):
            for side in (1, -1):
                mv = side * moves[j, idx]
                out[(cmb, side, j)] = (len(idx), (mv >= -BAND).mean(), base_win[j, side][bar[idx]].mean(),
                                       mv.mean(), base_mv[j, side][bar[idx]].mean())
    return cols, out


def main() -> None:
    mins = S.from_minutes()
    yh = S.from_yahoo()
    F, moves, bar, day = features(mins)
    t = mins.index
    tr = np.asarray(t < pd.Timestamp(TRAIN_END, tz=S.IST))
    te = np.asarray((t >= pd.Timestamp(TRAIN_END, tz=S.IST)) & (t < pd.Timestamp(TEST_END, tz=S.IST)))
    cols, s_tr = score(F, moves, bar, tr)
    _, s_te = score(F, moves, bar, te)
    F2, moves2, bar2, _ = features(yh)
    _, s_fr = score(F2, moves2, bar2, np.ones(len(yh), dtype=bool))
    hold_names = list(HOLDS)
    name = lambda k: f"{' + '.join(cols[i] for i in k[0])} → bet {'UP' if k[1] > 0 else 'DOWN'}, hold {hold_names[k[2]]}"  # noqa: E731
    out = ["# 30-minute Nifty: search for a rule that beats random timing\n",
           "**Research only.** Train 2021-05..2023, test 2024..2026-07, fresh = Yahoo 30-minute bars 2026-10..12. "
           f"Random = all bars at the same time of day with the same hold. Seller WIN = ends no more than {BAND:g} pts against. "
           "Index points only, no options or costs.\n"]
    for metric, k_obs, k_base, label in (("seller", 1, 2, "WIN % above random"), ("buyer", 3, 4, "avg pts above random")):
        cand = [(k, v) for k, v in s_tr.items() if v[0] >= MIN_N]
        cand.sort(key=lambda kv: -(kv[1][k_obs] - kv[1][k_base]))
        rows, held, fresh_held = [], 0, 0
        fmt = (lambda x: f"{100 * x:+.0f}") if metric == "seller" else (lambda x: f"{x:+.1f}")
        for k, v in cand[:TOP]:
            w = s_te.get(k)
            fz = s_fr.get(k)
            ok = w is not None and w[0] >= 30 and w[k_obs] > w[k_base]
            held += ok
            fok = fz is not None and fz[0] >= 5 and fz[k_obs] > fz[k_base]
            fresh_held += fok
            rows.append([name(k), v[0], f"{100 * v[1]:.0f}%" if metric == "seller" else f"{v[3]:+.1f}", fmt(v[k_obs] - v[k_base]),
                         w[0] if w else 0, (f"{100 * w[1]:.0f}%" if metric == "seller" else f"{w[3]:+.1f}") if w else "-",
                         fmt(w[k_obs] - w[k_base]) if w else "-", fz[0] if fz else 0, fmt(fz[k_obs] - fz[k_base]) if fz else "-",
                         "✅" if ok else ""])
        alltest = [s_te[k] for k, v in s_tr.items() if v[0] >= MIN_N and k in s_te and s_te[k][0] >= 30]
        share = np.mean([w[k_obs] > w[k_base] for w in alltest])
        hdr = ["rule", "train n", "train " + ("WIN" if metric == "seller" else "avg pts"), "train vs random",
               "test n", "test " + ("WIN" if metric == "seller" else "avg pts"), "test vs random", "fresh n", "fresh vs random", "held in test"]
        out.append(f"\n## Best {TOP} by the {metric} score ({label}) in 2021–2023\n")
        out.append("| " + " | ".join(hdr) + " |\n|" + "---|" * len(hdr))
        out += ["| " + " | ".join(map(str, r)) + " |" for r in rows]
        out.append(f"\nLuck check: {held} of {TOP} top picks beat random in the test years; of ALL {len(alltest)} rules, "
                   f"{100 * share:.0f}% beat random in the test years. Fresh 2026-10..12: {fresh_held} of {TOP} beat random.\n")
    text = "\n".join(out) + "\nResearch only; not a guarantee.\n"
    (HERE / "search_results.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
