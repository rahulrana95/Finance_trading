"""Large-cap stocks: which rule combinations work on the most reliable ones? (research, T4.27)

Universe: today's Nifty 100 plus seven former large caps that fell out (Yes Bank, Vodafone
Idea, Zee, Bandhan Bank, Biocon, Aurobindo, IGL). Yahoo adjusted closes, 2013 to 2026.

Point in time, no look-ahead:
- Each January the "reliable 20" are re-chosen from the stocks with 5 years of history,
  using ONLY those 5 years (volatility, max drawdown, losing years, worst year).
- Every combination of universe x stock pick x stock trend filter x market filter x
  rebalance is simulated 2018-2026 on that changing list (daily returns, decisions at
  rebalance dates using data up to the day before).
- Each January from 2021 a rule fixed in advance picks one combination using only earlier
  years (best return per unit of drawdown, drawdown under 25%). Its next-year result is the
  honest number.

Costs 0.2% per side on turnover; cash earns 6% a year; before income tax. Long only,
delivery (AGENTS.md section 10). Research only; nothing here sends orders.
"""

from __future__ import annotations

import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "stocks"
OUT = Path(__file__).resolve().parent
COST = 0.002
CASH = 0.06
START, END = "2018-01-01", "2026-12-31"
TEST_YEARS = range(2021, 2027)


def load() -> tuple[pd.DataFrame, pd.Series]:
    frames = {}
    for f in (DATA / "px").glob("*.csv"):
        s = pd.read_csv(f, parse_dates=["day"]).drop_duplicates("day").set_index("day")["adj"]
        frames[f.stem] = s
    nifty = frames.pop("_NSEI")
    px = pd.DataFrame(frames).sort_index()
    px = px[px.index.dayofweek < 5].loc["2013":]
    # ignore impossible one-day jumps from bad ticks (> +/-60%)
    r = px.pct_change(fill_method=None)
    px = px.mask((r.abs() > 0.6) & (r.shift(-1).abs() > 0.4))
    return px.ffill(limit=5), nifty.reindex(px.index).ffill()


def reliability(px: pd.DataFrame, year: int) -> pd.Series:
    """Score from the 5 calendar years before `year` only. Lower = steadier."""
    w = px.loc[f"{year - 5}-01-01" : f"{year - 1}-12-31"]
    ok = w.notna().mean() > 0.97
    w = w.loc[:, ok].ffill()
    r = w.pct_change(fill_method=None)
    vol = r.std() * np.sqrt(250)
    dd = (w / w.cummax() - 1).min()
    yearly = w.resample("YE").last().pct_change(fill_method=None).iloc[1:]
    first = w.resample("YE").last().iloc[0] / w.iloc[0] - 1
    yearly = pd.concat([first.to_frame().T, yearly])
    lose = (yearly < 0).sum()
    worst = yearly.min()
    score = (vol.rank() + (-dd).rank() + lose.rank() + (-worst).rank()) / 4
    return score.sort_values()


def rsi(px: pd.DataFrame, n: int = 14) -> pd.DataFrame:
    d = px.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    dn = (-d).clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn)


PICKS = {
    "all": None,
    "mom12_5": ("mom12", 5), "mom12_10": ("mom12", 10),
    "mom6_5": ("mom6", 5), "mom6_10": ("mom6", 10),
    "lowvol_5": ("lowvol", 5), "lowvol_10": ("lowvol", 10),
    "near_high_5": ("high52", 5), "near_high_10": ("high52", 10),
    "dip_5": ("dip", 5), "dip_10": ("dip", 10),
}  # fmt: skip
TRENDS = ("none", "above200", "above100", "ema50_200")
MARKETS = ("none", "nifty200")
REBAL = ("M", "Q")
UNIVERSES = ("reliable20", "all_large")


def simulate(px: pd.DataFrame, nifty: pd.Series, members: dict[int, list[str]], pick: str,
             trend: str, market: str, rebal: str, feats: dict) -> pd.Series:  # fmt: skip
    days = px.loc[START:END].index
    cols = list(px.columns)
    col = {c: i for i, c in enumerate(cols)}
    ret = px.pct_change(fill_method=None).loc[days].fillna(0.0).to_numpy()
    pos = px.index.get_indexer(days)
    period = days.to_period(rebal)
    is_rebal = np.r_[True, period[1:] != period[:-1]]
    w = np.zeros(len(cols))
    out = np.zeros(len(days))
    cash_d = (1 + CASH) ** (1 / 250) - 1
    pxa = px.to_numpy()
    fa = {k: v.to_numpy() for k, v in feats.items()}
    for i, d in enumerate(days):
        if is_rebal[i]:
            p = pos[i] - 1  # decisions use the previous day's data
            names = [col[s] for s in members[d.year] if np.isfinite(pxa[p, col[s]])]
            if trend != "none":
                names = [j for j in names if fa[trend][p, j]]
            if market == "nifty200" and not fa["nifty_up"][p]:
                names = []
            n_slots = len(names)
            if PICKS[pick]:
                kind, n_slots = PICKS[pick]
                vals = [(fa[kind][p, j], j) for j in names if np.isfinite(fa[kind][p, j])]
                vals.sort(reverse=kind not in ("lowvol", "dip"))
                names = [j for _, j in vals[:n_slots]]
                if kind == "dip":  # most oversold reliable names, only if RSI < 40
                    names = [j for j in names if fa["dip"][p, j] < 40]
            new = np.zeros(len(cols))
            if names:
                new[names] = 1.0 / max(n_slots, 1)
            out[i] -= np.abs(new - w).sum() * COST
            w = new
        cash = 1 - w.sum()
        out[i] += float(w @ ret[i]) + cash * cash_d
        grown = w * (1 + ret[i])
        tot = grown.sum() + cash * (1 + cash_d)
        w = grown / tot
    return pd.Series(out, index=days)


def yearly(r: pd.Series) -> pd.Series:
    return (1 + r).groupby(r.index.year).prod() - 1


def maxdd(r: pd.Series) -> float:
    eq = (1 + r).cumprod()
    return float((eq / eq.cummax() - 1).min())


def main() -> None:
    px, nifty = load()
    print("stocks", px.shape[1], px.index[0].date(), px.index[-1].date())
    years = range(2018, 2027)
    rel = {y: reliability(px, y) for y in years}
    members = {
        "reliable20": {y: list(rel[y].index[:20]) for y in years},
        "all_large": {y: list(px.columns[px.loc[: f"{y - 1}-12-31"].notna().sum() > 260]) for y in years},
    }
    for y in (2018, 2021, 2024, 2026):
        print(y, "reliable 20:", ", ".join(members["reliable20"][y]))
    r_ = px.pct_change(fill_method=None)
    feats = {
        "mom12": px.shift(21) / px.shift(252) - 1,
        "mom6": px.shift(21) / px.shift(126) - 1,
        "lowvol": r_.rolling(126).std(),
        "high52": px / px.rolling(252).max(),
        "dip": rsi(px),
        "above200": px > px.rolling(200).mean(),
        "above100": px > px.rolling(100).mean(),
        "ema50_200": px.ewm(span=50).mean() > px.ewm(span=200).mean(),
        "nifty_up": nifty > nifty.rolling(200).mean(),
    }
    combos = list(itertools.product(UNIVERSES, PICKS, TRENDS, MARKETS, REBAL))
    print("combos", len(combos))
    res = {}
    for k, c in enumerate(combos):
        res[c] = simulate(px, nifty, members[c[0]], *c[1:], feats)
        if k % 50 == 0:
            print(k, file=sys.stderr)
    R = pd.DataFrame(res)
    R.columns = ["|".join(c) for c in combos]
    R.to_pickle(DATA / "large_cap_combo_returns.pkl")
    report(R, nifty, members)


def report(R: pd.DataFrame, nifty: pd.Series, members: dict) -> None:
    Y = R.apply(yearly)
    nret = nifty.pct_change(fill_method=None).loc[START:END].fillna(0)
    lines = ["# Large caps: rule combinations on the most reliable stocks\n"]
    lines.append("Each year's 'reliable 20' (chosen from the 5 years before it):\n")
    for y in (2018, 2021, 2024, 2026):
        lines.append(f"- {y}: {', '.join(members['reliable20'][y])}")
    # walk-forward
    wf = []
    picks = []
    for y in TEST_YEARS:
        past = R.loc[: f"{y - 1}-12-31"]
        yrs = (past.index[-1] - past.index[0]).days / 365.25
        cagr = (1 + past).prod() ** (1 / yrs) - 1
        dd = past.apply(maxdd)
        score = (cagr / -dd).where(dd > -0.25, -np.inf)
        best = score.idxmax()
        picks.append((y, best, float(Y.at[y, best])))
        wf.append(R.loc[str(y), best])
    wf_r = pd.concat(wf)
    n_wf = nret.loc[wf_r.index]
    lines.append("\n## Honest result: walk-forward (combo chosen each January from earlier years only)\n")
    lines.append("Rule fixed in advance: highest CAGR / max drawdown, drawdown smaller than 25%.\n")
    lines.append("| Year | Chosen combo | Return | Nifty 50 |")
    lines.append("|---|---|---|---|")
    for (y, b, v), nv in zip(picks, yearly(n_wf)):
        lines.append(f"| {y} | `{b}` | {v:+.1%} | {nv:+.1%} |")
    yrs = (wf_r.index[-1] - wf_r.index[0]).days / 365.25
    lines.append(f"\nWalk-forward CAGR {((1 + wf_r).prod() ** (1 / yrs) - 1):+.1%}, max drawdown "
                 f"{maxdd(wf_r):.0%}; Nifty 50 same period CAGR {((1 + n_wf).prod() ** (1 / yrs) - 1):+.1%}, "
                 f"max drawdown {maxdd(n_wf):.0%}.")  # fmt: skip
    # full table, 2021-2026 (out of sample for the reliable-set choice)
    test = R.loc["2021":]
    yrs = (test.index[-1] - test.index[0]).days / 365.25
    t = pd.DataFrame({
        "cagr_21_26": (1 + test).prod() ** (1 / yrs) - 1,
        "maxdd_21_26": test.apply(maxdd),
        "losing_years": (Y.loc[2021:] < 0).sum(),
        "worst_year": Y.loc[2021:].min(),
        "cagr_18_20": (1 + R.loc[:"2020"]).prod() ** (1 / 3) - 1,
    })  # fmt: skip
    t.to_csv(OUT / "combos_2021_2026.csv", float_format="%.4f")
    lines.append(f"\n## All {len(t)} combos, 2021-2026 (hindsight view: for context only)\n")
    lines.append(f"- CAGR above 20%: {(t.cagr_21_26 > 0.20).sum()}; above 20% with drawdown under 25%: "
                 f"{((t.cagr_21_26 > 0.20) & (t.maxdd_21_26 > -0.25)).sum()}; "
                 f"above 20% with no losing year: {((t.cagr_21_26 > 0.20) & (t.losing_years == 0)).sum()}")  # fmt: skip
    nb = (1 + nret.loc["2021":]).prod() ** (1 / yrs) - 1
    lines.append(f"- Nifty 50 2021-2026: CAGR {nb:+.1%}, max drawdown {maxdd(nret.loc['2021':]):.0%}\n")
    for title, sub in (("Top 15 by CAGR", t.sort_values("cagr_21_26", ascending=False).head(15)),
                       ("Top 15 by CAGR with drawdown under 20%",
                        t[t.maxdd_21_26 > -0.20].sort_values("cagr_21_26", ascending=False).head(15))):  # fmt: skip
        lines.append(f"### {title}\n")
        lines.append("| Combo (universe, pick, stock filter, market filter, rebalance) | CAGR 21-26 | Max DD | Losing yrs | Worst yr | CAGR 18-20 |")
        lines.append("|---|---|---|---|---|---|")
        for c, row in sub.iterrows():
            lines.append(f"| `{c}` | {row.cagr_21_26:+.1%} | {row.maxdd_21_26:.0%} | {int(row.losing_years)} | "
                         f"{row.worst_year:+.0%} | {row.cagr_18_20:+.1%} |")  # fmt: skip
        lines.append("")
    yt = Y.loc[2021:]
    lines.append("### Yearly returns of a few reference combos\n")
    lines.append("| Combo | " + " | ".join(str(y) for y in yt.index) + " |")
    lines.append("|---|" + "---|" * len(yt.index))
    ny = yearly(nret.loc["2021":])
    lines.append("| Nifty 50 | " + " | ".join(f"{v:+.0%}" for v in ny) + " |")
    for c in ("reliable20|all|none|none|M", "reliable20|mom12_10|none|nifty200|M",
              "reliable20|lowvol_10|none|none|M", "all_large|mom12_10|none|nifty200|M",
              t.cagr_21_26.idxmax()):  # fmt: skip
        lines.append(f"| `{c}` | " + " | ".join(f"{v:+.0%}" for v in yt[c]) + " |")
    (OUT / "results.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:40]))


if __name__ == "__main__":
    main()
