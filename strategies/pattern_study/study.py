"""Which chart patterns work, on which Nifty 500 stocks, and do they keep working?

1. Patterns: 12 classic long setups (breakouts, support bounces, pullbacks, mean reversion)
   plus "support break" as an avoid/exit signal. Signal at day t's close, buy at t+1's open
   (no look-ahead). Each trade: stop 1.5 ATR, target 3 ATR (2R), at most 10 trading days;
   also plain 5/20/60-day returns. Costs 0.25% a round trip. Returns are also shown
   relative to Nifty over the same days (market-adjusted).
2. Train 2013-2020, test 2021-2026. A pattern "works" only if it is good in both.
3. Per stock: the best pattern of each stock in training, checked on test. If per-stock
   picks do no better than the pattern on all stocks, "this stock follows this pattern"
   is noise.
4. Sector leaders: top stocks per sector by trend quality, and a walk-forward test of
   buying last year's sector leaders.
5. Correlation: within and across sectors, beta to Nifty, and the least-correlated leaders.

Caveat: the stock list is today's Nifty 500, so stocks that fell out are missing
(survivorship bias makes all long results look better than they were).
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OHLC = ROOT / "data" / "stocks" / "ohlc"
SEED = ROOT / "v2" / "backend" / "src" / "steady" / "seeds" / "nifty500.json"
OUT = Path(__file__).resolve().parent
COST = 0.0025
TRAIN_END = pd.Timestamp("2020-12-31")
HOLD = 10
STOP_ATR, TARGET_ATR = 1.5, 3.0
MIN_EVENTS = 15  # per stock and pattern in training


def load() -> tuple[dict[str, pd.DataFrame], pd.Series, dict[str, str]]:
    info = {r["symbol"]: r["industry"] for r in json.loads(SEED.read_text())}
    frames = {}
    for sym in info:
        f = OHLC / f"{sym}.csv"
        if f.exists():
            frames[sym] = pd.read_csv(f, parse_dates=["day"], index_col="day")
    nifty = pd.read_csv(OHLC / "_NSEI.csv", parse_dates=["day"], index_col="day")["close"]
    days = nifty.index
    panel = {k: pd.DataFrame({s: d[k] for s, d in frames.items()}).reindex(days)
             for k in ("open", "high", "low", "close", "volume")}
    return panel, nifty, info


def rsi(c: pd.DataFrame, n: int) -> pd.DataFrame:
    d = c.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn.replace(0, np.nan))


def signals(p: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    o, h, l, c, v = (p[k] for k in ("open", "high", "low", "close", "volume"))
    pc = c.shift(1)
    vavg = v.rolling(20).mean().shift(1)
    ema = lambda n: c.ewm(span=n, adjust=False).mean()  # noqa: E731
    e20, e50, e200 = ema(20), ema(50), ema(200)
    s50, s200 = c.rolling(50).mean(), c.rolling(200).mean()
    hi20 = h.rolling(20).max().shift(1)
    lo60 = l.rolling(60).min().shift(1)
    rng = h - l
    mid = c.rolling(20).mean()
    sd = c.rolling(20).std()
    width = 4 * sd / mid
    macd = c.ewm(span=12, adjust=False).mean() - c.ewm(span=26, adjust=False).mean()
    sig = macd.ewm(span=9, adjust=False).mean()
    up_trend = (e50 > e200) & (c > e50)
    high52 = c > c.rolling(252).max().shift(1)
    return {
        "breakout_20d_volume": (c > hi20) & (v > 1.5 * vavg),
        "new_52w_high": high52 & ~high52.shift(1, fill_value=False).rolling(20).max().astype(bool),
        "support_bounce": (l <= lo60 * 1.01) & (c > lo60) & (c > o) & ((c - l) > 0.5 * rng),
        "pullback_to_ema20": up_trend & (l <= e20) & (c > e20),
        "rsi2_oversold_uptrend": (rsi(c, 2) < 10) & (c > s200),
        "golden_cross": (s50 > s200) & (s50.shift(1) <= s200.shift(1)),
        "gap_up_volume": (o > h.shift(1) * 1.02) & (v > 2 * vavg) & (c > o),
        "nr7_breakout": (rng.shift(1) <= rng.rolling(7).min().shift(1)) & (c > h.shift(1)),
        "squeeze_breakout": (width.shift(1) <= width.rolling(120).min().shift(1) * 1.05)
        & (c > mid + 2 * sd),
        "three_down_days_uptrend": (c < pc) & (pc < c.shift(2)) & (c.shift(2) < c.shift(3))
        & (c > s200),
        "macd_cross_above_zero": (macd > sig) & (macd.shift(1) <= sig.shift(1)) & (macd > 0),
        "ema20_50_cross": (e20 > e50) & (e20.shift(1) <= e50.shift(1)) & (c > e200),
        "support_break_AVOID": (c < lo60) & (pc >= lo60.shift(1)),
    }


def atr(p: dict[str, pd.DataFrame], n: int = 14) -> pd.DataFrame:
    pc = p["close"].shift(1)
    tr = pd.concat([p["high"] - p["low"], (p["high"] - pc).abs(), (p["low"] - pc).abs()]).groupby(level=0).max()
    return tr.reindex(p["close"].index).ewm(alpha=1 / n, adjust=False).mean()


def events(p, nifty, sigs) -> pd.DataFrame:
    O, H, L, C = (p[k].to_numpy() for k in ("open", "high", "low", "close"))
    A = atr(p).to_numpy()
    N = nifty.reindex(p["close"].index).ffill().to_numpy()
    T = len(C)
    days = p["close"].index
    syms = np.array(p["close"].columns)
    rows = []
    for name, s in sigs.items():
        t, j = np.nonzero(s.fillna(False).to_numpy())
        ok = (t + 61 < T)
        t, j = t[ok], j[ok]
        entry = O[t + 1, j]
        a = A[t, j]
        good = np.isfinite(entry) & (entry > 0) & np.isfinite(a) & (a > 0)
        t, j, entry, a = t[good], j[good], entry[good], a[good]
        stop, target = entry - STOP_ATR * a, entry + TARGET_ATR * a
        # stop/target walk: day t+1 .. t+HOLD (stop checked first: conservative)
        idx = t[:, None] + 1 + np.arange(HOLD)[None, :]
        hh, ll = H[idx, j[:, None]], L[idx, j[:, None]]
        hit_s = ll <= stop[:, None]
        hit_t = hh >= target[:, None]
        first_s = np.where(hit_s.any(1), hit_s.argmax(1), HOLD)
        first_t = np.where(hit_t.any(1), hit_t.argmax(1), HOLD)
        last = C[t + HOLD, j]
        exitp = np.where(first_s <= first_t, np.where(first_s < HOLD, stop, last), target)
        exitp = np.where((first_s == HOLD) & (first_t == HOLD), last, exitp)
        trade = exitp / entry - 1 - COST
        fwd = {k: C[t + k, j] / entry - 1 - COST for k in (5, 20, 60)}
        mkt = {k: N[t + k] / N[t + 1] - 1 for k in (5, 20, 60)}
        rows.append(pd.DataFrame({
            "pattern": name, "day": days[t], "symbol": syms[j], "trade": trade,
            "win": trade > 0,
            **{f"r{k}": fwd[k] for k in fwd}, **{f"x{k}": fwd[k] - mkt[k] for k in fwd},
        }))
    ev = pd.concat(rows, ignore_index=True)
    return ev.dropna(subset=["trade", "r5", "r20", "r60"])


def monthly_t(ev: pd.DataFrame, col: str) -> float:
    """t-stat of the mean across months (events in a month are not independent)."""
    m = ev.groupby(ev["day"].dt.to_period("M"))[col].mean()
    return float(m.mean() / (m.std() / np.sqrt(len(m)))) if len(m) > 2 else np.nan


def pattern_table(ev: pd.DataFrame) -> pd.DataFrame:
    out = []
    for (name, half), g in ev.groupby(["pattern", ev["day"] > TRAIN_END]):
        out.append({
            "pattern": name, "period": "test 2021-26" if half else "train 2013-20",
            "events": len(g), "win%": 100 * g["win"].mean(), "avg_trade%": 100 * g["trade"].mean(),
            "t": monthly_t(g, "trade"), "r20%": 100 * g["r20"].mean(),
            "vs_nifty20%": 100 * g["x20"].mean(), "vs_nifty60%": 100 * g["x60"].mean(),
        })
    return pd.DataFrame(out)


def baseline(p, nifty) -> pd.DataFrame:
    """Same stop/target trade on every stock-day: what 'no pattern' earns."""
    rnd = pd.DataFrame(np.random.default_rng(7).random(p["close"].shape) < 0.02,
                       index=p["close"].index, columns=p["close"].columns)
    return events(p, nifty, {"random_day_BASELINE": rnd})


def per_stock(ev: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, float]]:
    ev = ev[ev["pattern"] != "support_break_AVOID"]
    tr, te = ev[ev["day"] <= TRAIN_END], ev[ev["day"] > TRAIN_END]
    a = tr.groupby(["symbol", "pattern"])["trade"].agg(["mean", "count"])
    b = te.groupby(["symbol", "pattern"])["trade"].agg(["mean", "count"])
    j = a.join(b, lsuffix="_train", rsuffix="_test").dropna()
    j = j[(j["count_train"] >= MIN_EVENTS) & (j["count_test"] >= 5)]
    rank_corr = j["mean_train"].rank().corr(j["mean_test"].rank())
    best = j.sort_values("mean_train").groupby(level="symbol").tail(1)
    generic = te.groupby("pattern")["trade"].mean()
    pats = best.index.get_level_values("pattern")
    stats = {
        "pairs": len(j),
        "spearman_train_vs_test": rank_corr,
        "best_pick_train%": 100 * best["mean_train"].mean(),
        "best_pick_test%": 100 * best["mean_test"].mean(),
        "same_pattern_all_stocks_test%": 100 * generic.reindex(pats).mean(),
        "best_pick_test_positive_share%": 100 * (best["mean_test"] > 0).mean(),
    }
    # stocks whose pattern held up in both halves (candidates, not proof)
    steady = j[(j["mean_train"] > 0.01) & (j["mean_test"] > 0.01) & (j["count_test"] >= 8)]
    return steady.sort_values("mean_test", ascending=False), stats


def quality(close: pd.Series) -> dict[str, float]:
    c = close.dropna()
    r = c.pct_change().dropna()
    yrs = len(c) / 252
    roll = c.pct_change(252).dropna()
    dd = (c / c.cummax() - 1).min()
    return {
        "cagr%": 100 * ((c.iloc[-1] / c.iloc[0]) ** (1 / yrs) - 1),
        "pos_12m%": 100 * (roll > 0).mean(),
        "maxdd%": 100 * dd,
        "sharpe": r.mean() / r.std() * np.sqrt(252),
    }


def leaders(p, info, at: pd.Timestamp, years: int = 3) -> pd.DataFrame:
    c = p["close"].loc[at - pd.DateOffset(years=years): at]
    rows = []
    for s in c.columns:
        if c[s].notna().sum() < 252 * years * 0.9:
            continue
        rows.append({"symbol": s, "sector": info[s], **quality(c[s])})
    q = pd.DataFrame(rows)
    q["score"] = (q.groupby("sector")[["sharpe", "pos_12m%", "maxdd%"]]
                  .rank(pct=True).mean(axis=1))
    return q.sort_values(["sector", "score"], ascending=[True, False])


def leaders_walk_forward(p, info, nifty) -> pd.DataFrame:
    """Each January, buy the top stock per sector by the prior 3 years; hold a year."""
    rows = []
    close = p["close"]
    for y in range(2017, 2027):
        start = close.index[close.index >= pd.Timestamp(f"{y}-01-01")][0]
        prev = close.index[close.index < start][-1]
        end_i = close.index[close.index < pd.Timestamp(f"{y + 1}-01-01")][-1]
        q = leaders(p, info, prev)
        top = q.groupby("sector").head(1)["symbol"]
        ret = lambda syms: (close.loc[end_i, syms] / close.loc[start, syms] - 1).mean()  # noqa: E731
        everyone = q["symbol"]
        rows.append({"year": y, "leaders%": 100 * ret(top), "all_stocks%": 100 * ret(everyone),
                     "nifty%": 100 * (nifty.loc[end_i] / nifty.loc[start] - 1), "n": len(top)})
    return pd.DataFrame(rows)


def correlations(p, info, nifty, picks: list[str]) -> dict[str, object]:
    r = p["close"].iloc[-504:].pct_change().iloc[1:]
    r = r.loc[:, r.notna().mean() > 0.95]
    cm = r.corr()
    sec = pd.Series({s: info[s] for s in cm.columns})
    within, across = [], []
    m = cm.to_numpy()
    iu = np.triu_indices_from(m, 1)
    same = sec.to_numpy()[iu[0]] == sec.to_numpy()[iu[1]]
    within, across = m[iu][same].mean(), m[iu][~same].mean()
    # sector averages (equal weight) and their correlation
    sector_ret = r.T.groupby(sec).mean().T
    scm = sector_ret.corr()
    n = nifty.reindex(r.index).pct_change()
    beta = r.apply(lambda col: col.cov(n) / n.var())
    picks = [s for s in picks if s in cm.columns]
    return {"within": within, "across": across, "sector_corr": scm,
            "beta": beta, "pick_corr": cm.loc[picks, picks], "avg_stock_corr": m[iu].mean()}


def fmt(df: pd.DataFrame) -> str:
    return df.to_markdown(index=False, floatfmt=".2f")


def main() -> None:
    p, nifty, info = load()
    sigs = signals(p)
    ev = events(p, nifty, sigs)
    base = baseline(p, nifty)
    table = pattern_table(pd.concat([ev, base]))
    steady, stats = per_stock(ev)
    today = p["close"].index[-1]
    lead = leaders(p, info, today)
    top3 = lead.groupby("sector").head(3)
    wf = leaders_walk_forward(p, info, nifty)
    corr = correlations(p, info, nifty, list(lead.groupby("sector").head(1)["symbol"]))
    # today's live setups among the patterns that held up out of sample
    last = {k: v.iloc[-1] for k, v in sigs.items()}
    live = [(k, s) for k, ser in last.items() for s, on in ser.items() if bool(on)]

    ev.to_csv(OUT / "events.csv.gz", index=False)
    lead.to_csv(OUT / "sector_scores.csv", index=False, float_format="%.3f")
    corr["sector_corr"].round(2).to_csv(OUT / "sector_correlation.csv")
    with open(OUT / "results_raw.md", "w") as f:
        f.write(f"data to {today.date()}, {p['close'].shape[1]} stocks\n\n## Patterns\n")
        f.write(fmt(table.sort_values(["period", "avg_trade%"], ascending=[False, False])))
        f.write("\n\n## Per-stock persistence\n")
        f.write(json.dumps({k: round(float(v), 3) for k, v in stats.items()}, indent=1))
        f.write("\n\n## Stock+pattern pairs good in both halves (top 40)\n")
        f.write(fmt(steady.head(40).reset_index().assign(
            mean_train=lambda d: 100 * d.mean_train, mean_test=lambda d: 100 * d.mean_test)))
        f.write("\n\n## Top 3 per sector (3 years to today)\n")
        f.write(fmt(top3[["sector", "symbol", "cagr%", "pos_12m%", "maxdd%", "sharpe", "score"]]))
        f.write("\n\n## Sector leaders walk-forward\n" + fmt(wf))
        f.write("\n\n## Correlation\n")
        f.write(f"avg pair {corr['avg_stock_corr']:.2f}, within sector {corr['within']:.2f}, "
                f"across {corr['across']:.2f}\n\n")
        f.write(corr["sector_corr"].round(2).to_markdown())
        f.write("\n\n### Leaders' correlation\n" + corr["pick_corr"].round(2).to_markdown())
        f.write("\n\n### Leaders' beta\n" + corr["beta"].reindex(corr["pick_corr"].index).round(2).to_markdown())
        f.write("\n\n## Live signals on the last day\n")
        f.write("\n".join(f"- {k}: {s}" for k, s in sorted(live)))
    print(open(OUT / "results_raw.md").read()[:6000])


if __name__ == "__main__":
    main()
