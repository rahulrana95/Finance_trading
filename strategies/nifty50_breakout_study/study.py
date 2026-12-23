"""Which conditions predict a good breakout in Nifty 50 stocks? (T4.35)

A breakout: a stock closes above its highest high of the previous 50 trading days, and it is
the first such close in 10 days. We buy at the next day's open and look at the next 20 days:
  - follow-through: price reaches entry + 2 ATR before entry - 1 ATR (a stop hit on the same
    day as the target counts as a stop);
  - 20-day return after 0.45% round-trip costs, and that return minus Nifty's (excess).
Every condition is measured at the breakout day's close, so nothing looks ahead.

Method: cut points are set on 2015-2020 (train) and checked on 2021-2026 (test). A condition
counts only if it beats all breakouts in BOTH periods. t-stats are clustered by month because
breakouts bunch together in rallies. Baseline: every stock-day, same exits.

Part B asks the other question: when a stock is within 3% under its 50-day high, what makes a
breakout in the next 10 days more likely?

Data: data/stocks/ohlc (Yahoo, split and dividend adjusted). Stocks: today's Nifty 50, so
stocks that left the index are missing (survivorship bias: results look better than reality).
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OHLC = ROOT / "data" / "stocks" / "ohlc"
HERE = Path(__file__).resolve().parent

NIFTY50 = """ADANIENT ADANIPORTS APOLLOHOSP ASIANPAINT AXISBANK BAJAJ-AUTO BAJFINANCE BAJAJFINSV BEL
BHARTIARTL CIPLA COALINDIA DRREDDY EICHERMOT ETERNAL GRASIM HCLTECH HDFCBANK HDFCLIFE HINDALCO
HINDUNILVR ICICIBANK INDIGO INFY ITC JIOFIN JSWSTEEL KOTAKBANK LT M&M MARUTI MAXHEALTH NESTLEIND
NTPC ONGC POWERGRID RELIANCE SBILIFE SBIN SHRIRAMFIN SUNPHARMA TATACONSUM TMPV TATASTEEL TCS TECHM
TITAN TRENT ULTRACEMCO WIPRO""".split()

LOOK = 50          # breakout above the highest high of the last 50 days
GAP = 10           # first breakout in 10 days
HOLD = 20          # trading days we follow each breakout
TARGET, STOP = 2.0, 1.0  # in ATRs from the entry
COST = 0.0045      # round trip: delivery charges and slippage
START, SPLIT = "2015-01-01", "2021-01-01"
NEAR = 0.03        # part B: within 3% under the 50-day high
SOON = 10          # part B: breakout within 10 days


def load(sym: str) -> pd.DataFrame:
    df = pd.read_csv(OHLC / f"{sym.replace('^', '_')}.csv", parse_dates=["day"], index_col="day")
    return df[~df.index.duplicated()].dropna()


def atr(df: pd.DataFrame, n: int) -> pd.Series:
    pc = df.close.shift()
    tr = pd.concat([df.high - df.low, (df.high - pc).abs(), (df.low - pc).abs()], axis=1).max(axis=1)
    return tr.rolling(n).mean()


def rsi(c: pd.Series, n: int = 14) -> pd.Series:
    d = c.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn)


def outcomes(df: pd.DataFrame, a14: pd.Series) -> pd.DataFrame:
    """For every day t: buy at open t+1, follow HOLD days. Uses only days after t."""
    o, h, lo, c = df.open.values, df.high.values, df.low.values, df.close.values
    n = len(df)
    hit = np.full(n, np.nan)
    ret = np.full(n, np.nan)
    for t in range(n - HOLD - 1):
        e = o[t + 1]
        a = a14.iloc[t]
        if not (e > 0 and a > 0):
            continue
        up, down = e + TARGET * a, e - STOP * a
        res = 0.0
        for k in range(t + 1, t + 1 + HOLD):
            if lo[k] <= down:
                break
            if h[k] >= up:
                res = 1.0
                break
        hit[t] = res
        ret[t] = c[t + HOLD] / e - 1 - COST
    return pd.DataFrame({"hit": hit, "ret": ret}, index=df.index)


def features(df: pd.DataFrame, nifty: pd.DataFrame) -> pd.DataFrame:
    c, h, lo, v = df.close, df.high, df.low, df.volume
    prior_high = h.shift().rolling(LOOK).max()
    prior_low = lo.shift().rolling(LOOK).min()
    a14 = atr(df, 14)
    f = pd.DataFrame(index=df.index)
    f["level"] = prior_high
    f["close"] = c
    f["is_bo"] = c > prior_high
    # first breakout in GAP days
    f["is_bo"] &= ~f.is_bo.shift().rolling(GAP).max().fillna(0).astype(bool)
    f["squeeze"] = atr(df, 10).shift() / atr(df, 60).shift()           # < 1: quiet before the move
    f["base_depth"] = (prior_high - prior_low) / prior_high              # tight base = small
    # days since the 50-day high was set (how long the stock waited under it)
    f["base_days"] = h.shift().rolling(LOOK).apply(lambda x: LOOK - 1 - int(np.argmax(x)), raw=True)
    f["volume_x"] = v / v.shift().rolling(50).mean()
    rng = (h - lo).replace(0, np.nan)
    f["close_in_range"] = (c - lo) / rng                                 # 1 = closed at the high
    f["bo_size_atr"] = (c - prior_high) / a14
    f["above_200d"] = c / c.rolling(200).mean() - 1
    nc = nifty.close.reindex(df.index).ffill()
    f["rs_6m"] = (c / c.shift(126)) - (nc / nc.shift(126))
    f["nifty_up"] = (nc > nc.rolling(200).mean()).astype(float)
    touches = (h.shift() >= prior_high * 0.99).astype(float)
    f["touches"] = touches.rolling(LOOK).sum()                           # tests of the level
    f["run_up_20d"] = c.shift() / c.shift(21) - 1
    f["rsi14"] = rsi(c)
    f["new_52w_high"] = (c > h.shift().rolling(250).max()).astype(float)
    f["gap_up"] = (df.open > prior_high).astype(float)
    f["nr7_before"] = ((h - lo).shift() <= (h - lo).shift().rolling(7).min()).astype(float)
    f["higher_lows"] = (lo.shift().rolling(10).min() > lo.shift(10).rolling(10).min()).astype(float)
    f["vol_dryup"] = v.shift().rolling(10).mean() / v.shift().rolling(50).mean()
    f["near_high"] = c >= prior_high * (1 - NEAR)
    out = outcomes(df, a14)
    nret = (nc.shift(-HOLD) / nifty.open.reindex(df.index).ffill().shift(-1) - 1)
    f["hit"], f["ret"] = out.hit, out.ret
    f["excess"] = out.ret + COST - nret
    # part B target: a breakout within the next SOON days
    bo = (c > prior_high).astype(float)
    f["bo_soon"] = bo[::-1].rolling(SOON).max()[::-1].shift(-1)
    return f


NUMERIC = ["squeeze", "base_depth", "base_days", "volume_x", "close_in_range", "bo_size_atr",
           "above_200d", "rs_6m", "touches", "run_up_20d", "rsi14", "vol_dryup"]
FLAGS = ["nifty_up", "new_52w_high", "gap_up", "nr7_before", "higher_lows"]
LABEL = {
    "squeeze": "ATR(10)/ATR(60) before: quiet vs. wild",
    "base_depth": "Depth of the 50-day base",
    "base_days": "Days since the old high was set",
    "volume_x": "Volume vs. 50-day average",
    "close_in_range": "Close position in the day's range",
    "bo_size_atr": "How far above the level (ATRs)",
    "above_200d": "Distance above the 200-day average",
    "rs_6m": "6-month return minus Nifty's",
    "touches": "Days that tested the level (within 1%)",
    "run_up_20d": "Run-up in the 20 days before",
    "rsi14": "RSI(14) on breakout day",
    "vol_dryup": "Volume in the 10 days before vs. 50-day",
    "nifty_up": "Nifty above its 200-day average",
    "new_52w_high": "Also a 52-week high",
    "gap_up": "Opened above the level (gap)",
    "nr7_before": "Narrowest range in 7 days, the day before",
    "higher_lows": "Higher lows in the 10 days before",
}


def tstat(x: pd.Series) -> float:
    m = x.groupby(x.index.to_period("M")).mean()
    return float(m.mean() / (m.std(ddof=1) / np.sqrt(len(m)))) if len(m) > 2 else float("nan")


def summary(d: pd.DataFrame) -> dict:
    return {"n": len(d), "follow%": 100 * d.hit.mean(), "ret%": 100 * d.ret.mean(),
            "excess%": 100 * d.excess.mean(), "win%": 100 * (d.ret > 0).mean()}


def buckets(ev: pd.DataFrame) -> pd.DataFrame:
    tr, te = ev[ev.index < SPLIT], ev[ev.index >= SPLIT]
    base_tr, base_te = summary(tr), summary(te)
    rows = []
    for col in NUMERIC + FLAGS:
        if col in FLAGS:
            groups = [("yes", lambda d, c=col: d[c] == 1), ("no", lambda d, c=col: d[c] == 0)]
        else:
            q1, q2 = tr[col].quantile([1 / 3, 2 / 3])
            groups = [(f"low (< {q1:.2f})", lambda d, c=col, a=q1: d[c] < a),
                      (f"mid", lambda d, c=col, a=q1, b=q2: (d[c] >= a) & (d[c] < b)),
                      (f"high (≥ {q2:.2f})", lambda d, c=col, b=q2: d[c] >= b)]
        for name, sel in groups:
            a, b = tr[sel(tr)], te[sel(te)]
            if len(a) < 30 or len(b) < 30:
                continue
            sa, sb = summary(a), summary(b)
            rows.append({
                "condition": LABEL[col], "bucket": name,
                "train n": sa["n"], "train follow%": sa["follow%"], "train excess%": sa["excess%"],
                "test n": sb["n"], "test follow%": sb["follow%"], "test excess%": sb["excess%"],
                "test t": tstat(b.excess - te.excess.mean()) if len(b) else np.nan,
                "holds": (sa["follow%"] > base_tr["follow%"] + 3 and sb["follow%"] > base_te["follow%"] + 3
                          and sa["excess%"] > base_tr["excess%"] and sb["excess%"] > base_te["excess%"]),
                "col": col,
            })
    return pd.DataFrame(rows)


def main() -> None:
    nifty = load("^NSEI")
    frames = []
    for s in NIFTY50:
        f = features(load(s), nifty)
        f["symbol"] = s
        frames.append(f)
    allf = pd.concat(frames)
    allf = allf[(allf.index >= START) & allf.ret.notna()]
    ev = allf[allf.is_bo].dropna(subset=NUMERIC)
    days = allf.dropna(subset=["hit"])
    out = []
    p = lambda s="": out.append(s)  # noqa: E731
    fmt = lambda x: f"{x:.1f}"  # noqa: E731

    p("# Nifty 50 breakouts: what predicts a good one? (2015–2026)\n")
    p(f"Breakout = close above the highest high of the last {LOOK} days, first in {GAP} days. "
      f"Buy next open, follow {HOLD} days. Follow-through = +{TARGET:g} ATR before −{STOP:g} ATR. "
      f"Costs {100 * COST:.2f}% round trip. Cut points set on 2015–2020, checked on 2021–2026.\n")
    rows = []
    for name, d in [("Every stock-day (baseline)", days), ("All breakouts", ev)]:
        for per, x in [("2015–2020", d[d.index < SPLIT]), ("2021–2026", d[d.index >= SPLIT])]:
            s = summary(x)
            rows.append([name, per, s["n"], fmt(s["follow%"]), fmt(s["win%"]), f"{s['ret%']:+.2f}", f"{s['excess%']:+.2f}"])
    p(pd.DataFrame(rows, columns=["", "period", "n", "follow-through %", "20-day win %", "20-day return %", "vs Nifty %"]).to_markdown(index=False))
    p(f"\nRandom chance for +{TARGET:g} ATR before −{STOP:g} ATR is about 33%. t-stat of all breakouts' excess "
      f"return (test): {tstat(ev[ev.index >= SPLIT].excess):.2f}\n")

    b = buckets(ev)
    p("## Each condition on its own\n")
    p("✅ = beats all breakouts by 3+ points of follow-through and on excess return, in BOTH periods.\n")
    show = b.copy()
    show["holds"] = show.holds.map({True: "✅", False: ""})
    for c in ["train follow%", "train excess%", "test follow%", "test excess%", "test t"]:
        show[c] = show[c].map(lambda x: f"{x:.1f}" if "follow" in c else f"{x:+.2f}")
    p(show.drop(columns="col").to_markdown(index=False))

    # combine the conditions that held, best train bucket of each, judged on test only
    held = b[b.holds].sort_values("train follow%", ascending=False)
    p("\n## Combining the conditions that held\n")
    tr, te = ev[ev.index < SPLIT], ev[ev.index >= SPLIT]

    def mask(d: pd.DataFrame, row: pd.Series) -> pd.Series:
        col, bucket = row.col, row.bucket
        if col in FLAGS:
            return d[col] == (1 if bucket == "yes" else 0)
        q1, q2 = tr[col].quantile([1 / 3, 2 / 3])
        if bucket.startswith("low"):
            return d[col] < q1
        if bucket.startswith("high"):
            return d[col] >= q2
        return (d[col] >= q1) & (d[col] < q2)

    combos = []
    seen = []
    for _, r in held.iterrows():
        if r.col in seen:
            continue
        seen.append(r.col)
        rules = held[held.col.isin(seen)].drop_duplicates("col")
        m_tr = np.logical_and.reduce([mask(tr, x) for _, x in rules.iterrows()])
        m_te = np.logical_and.reduce([mask(te, x) for _, x in rules.iterrows()])
        a, c2 = summary(tr[m_tr]), summary(te[m_te])
        combos.append([" + ".join(f"{LABEL[x.col]}: {x.bucket}" for _, x in rules.iterrows()),
                       a["n"], fmt(a["follow%"]), f"{a['excess%']:+.2f}",
                       c2["n"], fmt(c2["follow%"]), fmt(c2["win%"]), f"{c2['excess%']:+.2f}",
                       f"{tstat(te[m_te].excess):.2f}" if c2["n"] > 2 else "-"])
    if combos:
        p(pd.DataFrame(combos, columns=["conditions (added one at a time)", "train n", "train follow%", "train excess%",
                                        "test n", "test follow%", "test 20-day win%", "test excess%", "test t"]).to_markdown(index=False))
    else:
        p("No condition held in both periods.")

    # part B: what makes a breakout come soon?
    p(f"\n## Part B: when a stock is within {100 * NEAR:.0f}% under its 50-day high, what makes a breakout within {SOON} days likely?\n")
    near = allf[allf.near_high & ~(allf.close > allf.level) & allf.bo_soon.notna()].dropna(subset=["squeeze", "vol_dryup", "touches", "rs_6m"])
    ntr, nte = near[near.index < SPLIT], near[near.index >= SPLIT]
    rows = [["All near-high days", len(ntr), fmt(100 * ntr.bo_soon.mean()), len(nte), fmt(100 * nte.bo_soon.mean())]]
    for col in ["squeeze", "vol_dryup", "touches", "rs_6m", "run_up_20d", "above_200d"]:
        q1, q2 = ntr[col].quantile([1 / 3, 2 / 3])
        for name, sel in [(f"low (< {q1:.2f})", lambda d, c=col, a=q1: d[c] < a), (f"high (≥ {q2:.2f})", lambda d, c=col, b=q2: d[c] >= b)]:
            rows.append([f"{LABEL[col]}: {name}", int(sel(ntr).sum()), fmt(100 * ntr[sel(ntr)].bo_soon.mean()),
                         int(sel(nte).sum()), fmt(100 * nte[sel(nte)].bo_soon.mean())])
    for col in ["nifty_up", "higher_lows", "nr7_before"]:
        rows.append([f"{LABEL[col]}: yes", int((ntr[col] == 1).sum()), fmt(100 * ntr[ntr[col] == 1].bo_soon.mean()),
                     int((nte[col] == 1).sum()), fmt(100 * nte[nte[col] == 1].bo_soon.mean())])
    p(pd.DataFrame(rows, columns=["condition", "train n", f"train breakout in {SOON}d %", "test n", f"test breakout in {SOON}d %"]).to_markdown(index=False))

    # Nifty index itself
    nf = features(nifty.assign(volume=nifty.volume.replace(0, np.nan).fillna(1)), nifty)
    nf = nf[(nf.index >= START) & nf.is_bo & nf.ret.notna()]
    s = summary(nf)
    p(f"\n## The Nifty 50 index itself\n\n{s['n']} breakouts since 2015: follow-through {s['follow%']:.0f}%, "
      f"20-day win {s['win%']:.0f}%, average 20-day return {s['ret%']:+.2f}% after costs. "
      f"With Nifty above its 200-day: {100 * nf[nf.nifty_up == 1].hit.mean():.0f}% follow-through (n={int((nf.nifty_up == 1).sum())}); "
      f"below: {100 * nf[nf.nifty_up == 0].hit.mean():.0f}% (n={int((nf.nifty_up == 0).sum())}).\n")
    p("Stocks: today's Nifty 50, so ones that left the index are missing. Not a guarantee.")
    text = "\n".join(out) + "\n"
    (HERE / "results.md").write_text(text)
    ev.to_csv(HERE / "breakouts.csv.gz", float_format="%.4f")
    print(text)


if __name__ == "__main__":
    sys.exit(main())
