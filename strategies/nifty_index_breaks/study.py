"""Can we reliably predict a Nifty 50 index breakout (up through resistance) or support break
(down through support)? (T4.36)

Events, on the index itself (2008-2026):
  - up-break:   close above the highest high of the last N days (N = 20 and 50), first in 10 days;
  - down-break: close below the lowest low of the last N days, first in 10 days.
After each break we ask:
  - held:   no close back on the other side of the level in the next 10 days (not a false break);
  - follow: from the next open, price moves 2 ATR in the break's direction before 1 ATR against
            (random chance about 33%), within 20 days;
  - 20-day direction: the close 20 days later is beyond the entry in the break's direction.
Part B asks it before the event: when Nifty is within 1.5% of the level, will it break within
10 days?

Conditions are measured at the close (no look-ahead). Cut points are set on 2008-2016 and
checked on 2017-2026; a condition counts only if it beats the baseline by 5+ points in BOTH.
Breadth (share of today's Nifty 500 stocks above their 50-day average) exists from 2013 only
and carries survivorship bias, so it is reported separately.

Data: data/nifty.csv and data/vix.csv (Yahoo, fetched by fetch.py), data/stocks/ohlc for breadth.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
START, SPLIT = "2008-06-01", "2017-01-01"
GAP, HELD_DAYS, HOLD = 10, 10, 20
TARGET, STOP = 2.0, 1.0
NEAR, SOON = 0.015, 10
LABEL = {
    "trend": "Nifty vs its 200-day average",
    "slope50": "Nifty's 50-day change",
    "vix": "India VIX level",
    "vix_chg": "VIX change over 5 days",
    "squeeze": "ATR(10)/ATR(60): quiet vs. wild",
    "rsi14": "RSI(14)",
    "base_days": "Days since the level was set",
    "touches": "Days that tested the level (within 0.5%)",
    "close_pos": "Close position in the day's range",
    "breadth": "Share of stocks above their 50-day (2013+)",
}
FEATS = list(LABEL)


def load(name: str) -> pd.DataFrame:
    df = pd.read_csv(HERE / "data" / f"{name}.csv", parse_dates=["day"], index_col="day")
    return df[~df.index.duplicated()].sort_index()


def breadth() -> pd.Series:
    above = []
    for p in sorted((ROOT / "data" / "stocks" / "ohlc").glob("*.csv")):
        if p.name.startswith("_"):
            continue
        c = pd.read_csv(p, usecols=["day", "close"], parse_dates=["day"], index_col="day").close
        c = c[~c.index.duplicated()]
        above.append((c > c.rolling(50).mean()).where(c.rolling(50).count() == 50))
    b = pd.concat(above, axis=1)
    return b.mean(axis=1).where(b.count(axis=1) >= 200)


def frame(n: int, nifty: pd.DataFrame, vix: pd.Series, br: pd.Series) -> pd.DataFrame:
    o, h, lo, c = nifty.open, nifty.high, nifty.low, nifty.close
    pc = c.shift()
    tr = pd.concat([h - lo, (h - pc).abs(), (lo - pc).abs()], axis=1).max(axis=1)
    a14 = tr.rolling(14).mean()
    f = pd.DataFrame(index=nifty.index)
    f["hi"], f["lo"] = h.shift().rolling(n).max(), lo.shift().rolling(n).min()
    up, dn = c > f.hi, c < f.lo
    f["up"] = up & ~up.shift().rolling(GAP).max().fillna(0).astype(bool)
    f["dn"] = dn & ~dn.shift().rolling(GAP).max().fillna(0).astype(bool)
    f["trend"] = c / c.rolling(200).mean() - 1
    f["slope50"] = c / c.shift(50) - 1
    f["vix"] = vix.reindex(f.index).ffill()
    f["vix_chg"] = f.vix / f.vix.shift(5) - 1
    f["squeeze"] = tr.rolling(10).mean().shift() / tr.rolling(60).mean().shift()
    d = c.diff()
    g, l_ = d.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean(), (-d.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean()
    f["rsi14"] = 100 - 100 / (1 + g / l_)
    f["close_pos"] = (c - lo) / (h - lo).replace(0, np.nan)
    f["breadth"] = br.reindex(f.index)
    hs, ls = h.shift(), lo.shift()
    f["base_days_up"] = hs.rolling(n).apply(lambda x: n - 1 - int(np.argmax(x)), raw=True)
    f["base_days_dn"] = ls.rolling(n).apply(lambda x: n - 1 - int(np.argmin(x)), raw=True)
    f["touch_up"] = (hs >= f.hi * 0.995).astype(float).rolling(n).sum()
    f["touch_dn"] = (ls <= f.lo * 1.005).astype(float).rolling(n).sum()
    # outcomes (only days after t)
    cv, hv, lv, ov = c.values, h.values, lo.values, o.values
    m = len(f)
    res = {k: np.full(m, np.nan) for k in ("held_up", "held_dn", "follow_up", "follow_dn", "dir_up", "dir_dn")}
    hiv, lov = f.hi.values, f.lo.values
    for t in range(m - HOLD - 1):
        e, a = ov[t + 1], a14.iloc[t]
        if not (a > 0):
            continue
        res["held_up"][t] = float((cv[t + 1:t + 1 + HELD_DAYS] > hiv[t]).all())
        res["held_dn"][t] = float((cv[t + 1:t + 1 + HELD_DAYS] < lov[t]).all())
        for side, sgn in (("up", 1), ("dn", -1)):
            win = 0.0
            for k in range(t + 1, t + 1 + HOLD):
                adverse = lv[k] <= e - STOP * a if sgn > 0 else hv[k] >= e + STOP * a
                fav = hv[k] >= e + TARGET * a if sgn > 0 else lv[k] <= e - TARGET * a
                if adverse:
                    break
                if fav:
                    win = 1.0
                    break
            res[f"follow_{side}"][t] = win
            res[f"dir_{side}"][t] = float(sgn * (cv[t + HOLD] - e) > 0)
    for k, v in res.items():
        f[k] = v
    # part B: near the level, not through it; does it break within SOON days?
    f["near_up"] = (c >= f.hi * (1 - NEAR)) & (c <= f.hi)
    f["near_dn"] = (c <= f.lo * (1 + NEAR)) & (c >= f.lo)
    upb, dnb = up.astype(float), dn.astype(float)
    f["soon_up"] = upb[::-1].rolling(SOON).max()[::-1].shift(-1)
    f["soon_dn"] = dnb[::-1].rolling(SOON).max()[::-1].shift(-1)
    return f[f.index >= START]


def side_view(f: pd.DataFrame, side: str) -> pd.DataFrame:
    d = f.copy()
    d["base_days"], d["touches"] = d[f"base_days_{side}"], d[f"touch_{side}"]
    return d


def pct(x: pd.Series) -> str:
    return f"{100 * x.mean():.0f}" if len(x) else "-"


def table(ev: pd.DataFrame, outcome: str, base_tr: float, base_te: float) -> tuple[list, list]:
    tr, te = ev[ev.index < SPLIT], ev[ev.index >= SPLIT]
    rows, held = [], []
    for col in FEATS:
        src = tr if col != "breadth" else ev[ev.breadth.notna()]
        if src[col].notna().sum() < 30:
            continue
        q1, q2 = src[col].quantile([1 / 3, 2 / 3])
        for name, sel in ((f"low (< {q1:.2f})", lambda d, c=col, a=q1: d[c] < a),
                          ("mid", lambda d, c=col, a=q1, b=q2: (d[c] >= a) & (d[c] < b)),
                          (f"high (≥ {q2:.2f})", lambda d, c=col, b=q2: d[c] >= b)):
            a, b = tr[sel(tr)][outcome], te[sel(te)][outcome]
            ok = len(a) >= 12 and len(b) >= 12 and a.mean() > base_tr + 0.05 and b.mean() > base_te + 0.05
            if col == "breadth":
                ok = False  # too short to split; shown for information
            rows.append([LABEL[col], name, len(a), pct(a), len(b), pct(b), "✅" if ok else ""])
            if ok:
                held.append((LABEL[col], name, len(a), a.mean(), len(b), b.mean()))
    return rows, held


def main() -> None:
    nifty, vix = load("nifty"), load("vix").close
    nifty = nifty[nifty.index < pd.Timestamp.today().normalize()]  # drop today's unfinished bar
    br = breadth()
    out: list[str] = []
    p = out.append
    p("# Can we predict a Nifty 50 index breakout or support break? (2008–2026)\n")
    p(f"Up-break: close above the N-day high; down-break: close below the N-day low; first in {GAP} days. "
      f"**Held** = no close back through the level in {HELD_DAYS} days. **Follow** = {TARGET:g} ATR in the break's "
      f"direction before {STOP:g} ATR against, within {HOLD} days (random ≈ 33%). **20d right** = 20 days later the "
      f"index is further in the break's direction. Cut points from 2008–2016 (train), checked on 2017–2026 (test).\n")
    summary_rows, all_held = [], []
    for n in (20, 50):
        f = frame(n, nifty, vix, br)
        for side in ("up", "dn"):
            ev = side_view(f[f[side]], side).dropna(subset=[f"follow_{side}"])
            alld = f.dropna(subset=[f"follow_{side}"])
            for per, sel in (("2008–16", lambda d: d[d.index < SPLIT]), ("2017–26", lambda d: d[d.index >= SPLIT])):
                e, b = sel(ev), sel(alld)
                summary_rows.append([f"{n}-day {'breakout (up)' if side == 'up' else 'support break (down)'}", per, len(e),
                                     pct(e[f"held_{side}"]), pct(e[f"follow_{side}"]), pct(b[f"follow_{side}"]),
                                     pct(e[f"dir_{side}"]), pct(b[f"dir_{side}"])])
            for outcome, title in ((f"held_{side}", "held (not a false break)"), (f"follow_{side}", "follow-through")):
                tr, te = ev[ev.index < SPLIT], ev[ev.index >= SPLIT]
                rows, held = table(ev, outcome, tr[outcome].mean(), te[outcome].mean())
                all_held += [(f"{n}-day {side}", title, *h) for h in held]
                if n == 50:
                    continue
                p(f"\n### {n}-day {'breakout (up)' if side == 'up' else 'support break (down)'}: what predicts {title}?\n")
                p(f"All: train {pct(tr[outcome])}% (n={len(tr)}), test {pct(te[outcome])}% (n={len(te)}). "
                  "✅ = 5+ points better than all breaks in both periods.\n")
                p(pd.DataFrame(rows, columns=["condition", "bucket", "train n", "train %", "test n", "test %", "holds"]).to_markdown(index=False))
    p("\n## How often breaks work\n")
    p(pd.DataFrame(summary_rows, columns=["event", "period", "n", "held %", "follow %", "follow % random day",
                                          "20d right %", "20d right % random day"]).to_markdown(index=False))
    p("\n## Conditions that held in both periods (20- and 50-day)\n")
    if all_held:
        p(pd.DataFrame([[a, b, c, d, e, f"{100 * g:.0f}", h, f"{100 * i:.0f}"] for a, b, c, d, e, g, h, i in all_held],
                       columns=["event", "outcome", "condition", "bucket", "train n", "train %", "test n", "test %"]).to_markdown(index=False))
    else:
        p("None.")
    # part B
    p(f"\n## Part B: Nifty within {100 * NEAR:.1f}% of the 20-day level: will it break within {SOON} days?\n")
    f = frame(20, nifty, vix, br)
    rows = []
    for side, word in (("up", "high"), ("dn", "low")):
        near = side_view(f[f[f"near_{side}"] & f[f"soon_{side}"].notna()], side)
        tr, te = near[near.index < SPLIT], near[near.index >= SPLIT]
        rows.append([f"Near the 20-day {word}: all", len(tr), pct(tr[f"soon_{side}"]), len(te), pct(te[f"soon_{side}"]), ""])
        for col in ("trend", "slope50", "vix", "vix_chg", "squeeze", "rsi14", "touches"):
            q1, q2 = tr[col].quantile([1 / 3, 2 / 3])
            for name, sel in ((f"low (< {q1:.2f})", lambda d, c=col, a=q1: d[c] < a), (f"high (≥ {q2:.2f})", lambda d, c=col, b=q2: d[c] >= b)):
                a, b = tr[sel(tr)][f"soon_{side}"], te[sel(te)][f"soon_{side}"]
                ok = a.mean() > tr[f"soon_{side}"].mean() + 0.05 and b.mean() > te[f"soon_{side}"].mean() + 0.05
                rows.append([f"Near the {word}: {LABEL[col]} {name}", len(a), pct(a), len(b), pct(b), "✅" if ok else ""])
    p(pd.DataFrame(rows, columns=["condition", "train n", "train break %", "test n", "test break %", "holds"]).to_markdown(index=False))
    p("\nIndex data from Yahoo. Not a guarantee.")
    text = "\n".join(out) + "\n"
    (HERE / "results.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
